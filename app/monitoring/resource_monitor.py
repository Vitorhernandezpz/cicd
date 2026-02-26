import json
import os
import platform
import socket
import threading
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import psutil

from miscelaneous.logger import get_logger

logger = get_logger(__name__)


def _now_iso() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def _safe_float(value, default: float = 0.0) -> float:
    try:
        return float(value)
    except Exception:
        return default


def _split_csv(value: str, delimiter: str = ",") -> List[str]:
    return (value or "").split(delimiter)


def _strip_items(items: List[str]) -> List[str]:
    return [item.strip() for item in items]


def _filter_non_empty(items: List[str]) -> List[str]:
    return [item for item in items if item]


def _parse_paths_env(value: str) -> List[str]:
    raw_parts = _split_csv(value)
    stripped_parts = _strip_items(raw_parts)
    valid_parts = _filter_non_empty(stripped_parts)
    return valid_parts


def _default_paths_to_watch() -> List[str]:
    paths: List[str] = []
    for env_key in ("GKOFRETEDIR", "OUTPUTBIN"):
        v = os.getenv(env_key)
        if v:
            paths.append(v)
    paths.append(os.getcwd())
    # De-dup preservando ordem
    seen = set()
    unique: List[str] = []
    for p in paths:
        if p not in seen:
            unique.append(p)
            seen.add(p)
    return unique


@dataclass
class ResourceMonitorConfig:
    tag: str
    interval_seconds: int = 5
    paths_to_watch: Optional[List[str]] = None
    top_processes_every_seconds: int = 60
    top_processes_count: int = 5
    log_snapshots: bool = True
    write_files: bool = False
    log_dir: str = os.path.join("app", "logs")


class ResourceMonitor:
    """Monitora recursos da máquina (e opcionalmente do processo alvo) em background.

    - Grava amostras em CSV.
    - Grava metadados/summary em JSON.
    - Pode anexar PID/Popen para capturar métricas de processo (CPU, RSS, IO, filhos).

    Habilitação via env var (sugestão):
      RESOURCE_MONITOR_ENABLED=true|false
    Config:
      RESOURCE_MONITOR_INTERVAL_SECONDS=5
      RESOURCE_MONITOR_PATHS=C:\path1,C:\path2
    """

    def __init__(self, config: ResourceMonitorConfig):
        self._cfg = config
        self._stop = threading.Event()
        self._thread: Optional[threading.Thread] = None
        self._pid_lock = threading.Lock()
        self._target_pid: Optional[int] = None
        self._target_proc: Optional[psutil.Process] = None

        self._start_ts = time.monotonic()
        self._started_at_iso = _now_iso()

        self._log_dir_path: Optional[Path] = None
        self._csv_path: Optional[Path] = None
        self._meta_path: Optional[Path] = None
        self._csv_file = None
        self._csv_writer = None

        if self._cfg.write_files:
            self._log_dir_path = Path(self._cfg.log_dir)
            self._log_dir_path.mkdir(parents=True, exist_ok=True)

            safe_tag = "".join(ch if ch.isalnum() or ch in ("-", "_", ".") else "_" for ch in self._cfg.tag)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            self._csv_path = self._log_dir_path / f"resource_monitor_{safe_tag}_{timestamp}.csv"
            self._meta_path = self._log_dir_path / f"resource_monitor_{safe_tag}_{timestamp}.json"

        self._paths_to_watch = self._cfg.paths_to_watch if self._cfg.paths_to_watch else _default_paths_to_watch()

        self._last_disk = None
        self._last_disk_ts = None
        self._last_net = None
        self._last_net_ts = None
        self._last_proc_io = None
        self._last_proc_io_ts = None

        self._max_cpu = 0.0
        self._max_mem_percent = 0.0
        self._max_proc_rss_mb = 0.0

        if self._cfg.write_files:
            import csv

            assert self._csv_path is not None
            self._csv_file = open(self._csv_path, "w", newline="", encoding="utf-8")
            self._csv_writer = csv.DictWriter(self._csv_file, fieldnames=self._csv_fieldnames())
            self._csv_writer.writeheader()
            self._csv_file.flush()

        self._write_metadata(started=True)

    @staticmethod
    def enabled_from_env(default: bool = True) -> bool:
        raw = os.getenv("RESOURCE_MONITOR_ENABLED")
        if raw is None:
            return default
        return str(raw).strip().lower() in ("1", "true", "yes", "on")

    @staticmethod
    def config_from_env(tag: str) -> ResourceMonitorConfig:
        interval_raw = os.getenv("RESOURCE_MONITOR_INTERVAL_SECONDS", "5")
        try:
            interval = max(1, int(interval_raw))
        except ValueError:
            interval = 5

        paths_raw = os.getenv("RESOURCE_MONITOR_PATHS", "")
        paths = _parse_paths_env(paths_raw)

        top_every_raw = os.getenv("RESOURCE_MONITOR_TOP_EVERY_SECONDS", "60")
        try:
            top_every = max(10, int(top_every_raw))
        except ValueError:
            top_every = 60

        top_n_raw = os.getenv("RESOURCE_MONITOR_TOP_N", "5")
        try:
            top_n = max(0, int(top_n_raw))
        except ValueError:
            top_n = 5

        write_files_raw = os.getenv("RESOURCE_MONITOR_WRITE_FILES", "false")
        write_files = str(write_files_raw).strip().lower() in ("1", "true", "yes", "on")

        log_snapshots_raw = os.getenv("RESOURCE_MONITOR_LOG_SNAPSHOTS", "true")
        log_snapshots = str(log_snapshots_raw).strip().lower() in ("1", "true", "yes", "on")

        return ResourceMonitorConfig(
            tag=tag,
            interval_seconds=interval,
            paths_to_watch=paths or None,
            top_processes_every_seconds=top_every,
            top_processes_count=top_n,
            log_snapshots=log_snapshots,
            write_files=write_files,
        )

    def attach_pid(self, pid: int) -> None:
        with self._pid_lock:
            self._target_pid = pid
            try:
                self._target_proc = psutil.Process(pid)
                # Prime a medição
                self._target_proc.cpu_percent(interval=None)
            except Exception:
                self._target_proc = None

    def attach_popen(self, popen) -> None:
        try:
            pid = int(popen.pid)
        except Exception:
            return
        self.attach_pid(pid)

    def start(self) -> None:
        if self._thread is not None:
            return
        # Prime cpu_percent global
        psutil.cpu_percent(interval=None)
        self._thread = threading.Thread(target=self._run, name=f"ResourceMonitor:{self._cfg.tag}", daemon=True)
        self._thread.start()
        extra = " files=on" if self._cfg.write_files else " files=off"
        logger.info(f"[resource-monitor] started: tag={self._cfg.tag} interval={self._cfg.interval_seconds}s{extra}")

    def stop(self) -> None:
        self._stop.set()
        if self._thread is not None:
            self._thread.join(timeout=self._cfg.interval_seconds * 2)
        self._write_metadata(started=False)
        if self._cfg.write_files and self._csv_file is not None:
            try:
                self._csv_file.flush()
                self._csv_file.close()
            except Exception:
                pass
        logger.info(f"[resource-monitor] stopped: tag={self._cfg.tag}")

    @property
    def csv_path(self) -> str:
        return str(self._csv_path) if self._csv_path is not None else ""

    def _csv_fieldnames(self) -> List[str]:
        base = [
            "ts",
            "tag",
            "cpu_percent",
            "load_1",
            "load_5",
            "load_15",
            "mem_total_mb",
            "mem_available_mb",
            "mem_used_mb",
            "mem_percent",
            "swap_used_mb",
            "swap_percent",
            "disk_read_bps",
            "disk_write_bps",
            "net_recv_bps",
            "net_sent_bps",
            "proc_pid",
            "proc_cpu_percent",
            "proc_rss_mb",
            "proc_vms_mb",
            "proc_read_bps",
            "proc_write_bps",
            "proc_children",
        ]
        # Campos dinâmicos por path
        for i, _ in enumerate(self._paths_to_watch):
            base.extend(
                [
                    f"path_{i}",
                    f"disk_{i}_total_gb",
                    f"disk_{i}_free_gb",
                    f"disk_{i}_used_gb",
                    f"disk_{i}_percent",
                ]
            )
        return base

    def _write_metadata(self, started: bool) -> None:
        if not self._cfg.write_files:
            return

        if self._meta_path is None:
            return

        meta = {
            "tag": self._cfg.tag,
            "started_at": self._started_at_iso,
            "interval_seconds": self._cfg.interval_seconds,
            "paths_to_watch": self._paths_to_watch,
            "csv": str(self._csv_path) if self._csv_path is not None else None,
            "host": {
                "hostname": socket.gethostname(),
                "fqdn": socket.getfqdn(),
                "platform": platform.platform(),
                "python": platform.python_version(),
                "cpu_logical": psutil.cpu_count(logical=True),
                "cpu_physical": psutil.cpu_count(logical=False),
                "mem_total_mb": round(psutil.virtual_memory().total / 1024 / 1024, 2),
            },
            "target": {
                "pid": self._target_pid,
            },
            "summary": {
                "duration_seconds": round(time.monotonic() - self._start_ts, 2),
                "max_cpu_percent": round(self._max_cpu, 2),
                "max_mem_percent": round(self._max_mem_percent, 2),
                "max_proc_rss_mb": round(self._max_proc_rss_mb, 2),
            },
            "status": "running" if started and not self._stop.is_set() else "stopped",
            "written_at": _now_iso(),
        }

        try:
            with open(self._meta_path, "w", encoding="utf-8") as f:
                json.dump(meta, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.warning(f"[resource-monitor] failed to write metadata: {e}")

    def _run(self) -> None:
        last_top = 0.0

        while not self._stop.is_set():
            try:
                row = self._sample_row()
                if self._cfg.write_files and self._csv_writer is not None and self._csv_file is not None:
                    self._csv_writer.writerow(row)
                    self._csv_file.flush()

                if self._cfg.log_snapshots:
                    logger.info(self._format_snapshot_line(row))

                self._max_cpu = max(self._max_cpu, _safe_float(row.get("cpu_percent"), 0.0))
                self._max_mem_percent = max(self._max_mem_percent, _safe_float(row.get("mem_percent"), 0.0))
                self._max_proc_rss_mb = max(self._max_proc_rss_mb, _safe_float(row.get("proc_rss_mb"), 0.0))

                now = time.monotonic()
                if self._cfg.top_processes_count > 0 and (now - last_top) >= self._cfg.top_processes_every_seconds:
                    last_top = now
                    self._log_top_processes()

            except Exception as e:
                logger.warning(f"[resource-monitor] sample failed: {e}")

            self._stop.wait(self._cfg.interval_seconds)

    @staticmethod
    def _fmt_bps(value: float) -> str:
        # Formata bytes/s em B/s, KB/s, MB/s, GB/s
        units = ["B/s", "KB/s", "MB/s", "GB/s"]
        v = float(value)
        i = 0
        while v >= 1024.0 and i < len(units) - 1:
            v /= 1024.0
            i += 1
        if i == 0:
            return f"{v:.0f}{units[i]}"
        return f"{v:.1f}{units[i]}"

    def _format_snapshot_line(self, row: Dict[str, object]) -> str:
        tag = row.get("tag")
        cpu = row.get("cpu_percent")
        mem_used = row.get("mem_used_mb")
        mem_total = row.get("mem_total_mb")
        mem_pct = row.get("mem_percent")
        d_r = self._fmt_bps(_safe_float(row.get("disk_read_bps"), 0.0))
        d_w = self._fmt_bps(_safe_float(row.get("disk_write_bps"), 0.0))

        proc_pid = row.get("proc_pid")
        proc_cpu = row.get("proc_cpu_percent")
        proc_rss = row.get("proc_rss_mb")
        proc_children = row.get("proc_children")

        disks_parts: List[str] = []
        for i, path in enumerate(self._paths_to_watch):
            try:
                pct = row.get(f"disk_{i}_percent")
                free = row.get(f"disk_{i}_free_gb")
                disks_parts.append(f"disk[{i}]={pct}% free={free}GB")
            except Exception:
                continue

        proc_part = ""
        if proc_pid:
            proc_part = f" | proc(pid={proc_pid} cpu={proc_cpu}% rss={proc_rss}MB children={proc_children})"

        disks_part = ""
        if disks_parts:
            disks_part = " | " + " ".join(disks_parts[:2])

        return (
            f"[resource-monitor][{tag}] cpu={cpu}% mem={mem_used}/{mem_total}MB ({mem_pct}%) "
            f"diskIO(r={d_r} w={d_w}){disks_part}{proc_part}"
        )

    def _sample_row(self) -> Dict[str, object]:
        ts = _now_iso()
        cpu = psutil.cpu_percent(interval=None)

        load_1 = load_5 = load_15 = 0.0
        try:
            load_1, load_5, load_15 = os.getloadavg()
        except Exception:
            pass

        vm = psutil.virtual_memory()
        sm = psutil.swap_memory()

        disk_bps_r, disk_bps_w = self._disk_bps()
        net_bps_r, net_bps_s = self._net_bps()

        proc_metrics = self._process_metrics()

        row: Dict[str, object] = {
            "ts": ts,
            "tag": self._cfg.tag,
            "cpu_percent": round(cpu, 2),
            "load_1": round(load_1, 2),
            "load_5": round(load_5, 2),
            "load_15": round(load_15, 2),
            "mem_total_mb": round(vm.total / 1024 / 1024, 2),
            "mem_available_mb": round(vm.available / 1024 / 1024, 2),
            "mem_used_mb": round(vm.used / 1024 / 1024, 2),
            "mem_percent": round(vm.percent, 2),
            "swap_used_mb": round(sm.used / 1024 / 1024, 2),
            "swap_percent": round(sm.percent, 2),
            "disk_read_bps": round(disk_bps_r, 2),
            "disk_write_bps": round(disk_bps_w, 2),
            "net_recv_bps": round(net_bps_r, 2),
            "net_sent_bps": round(net_bps_s, 2),
            "proc_pid": proc_metrics.get("pid"),
            "proc_cpu_percent": proc_metrics.get("cpu_percent"),
            "proc_rss_mb": proc_metrics.get("rss_mb"),
            "proc_vms_mb": proc_metrics.get("vms_mb"),
            "proc_read_bps": proc_metrics.get("read_bps"),
            "proc_write_bps": proc_metrics.get("write_bps"),
            "proc_children": proc_metrics.get("children"),
        }

        for i, path in enumerate(self._paths_to_watch):
            row[f"path_{i}"] = path
            try:
                du = psutil.disk_usage(path)
                row[f"disk_{i}_total_gb"] = round(du.total / 1024 / 1024 / 1024, 2)
                row[f"disk_{i}_free_gb"] = round(du.free / 1024 / 1024 / 1024, 2)
                row[f"disk_{i}_used_gb"] = round(du.used / 1024 / 1024 / 1024, 2)
                row[f"disk_{i}_percent"] = round(du.percent, 2)
            except Exception:
                row[f"disk_{i}_total_gb"] = 0.0
                row[f"disk_{i}_free_gb"] = 0.0
                row[f"disk_{i}_used_gb"] = 0.0
                row[f"disk_{i}_percent"] = 0.0

        return row

    def _disk_bps(self) -> Tuple[float, float]:
        now = time.monotonic()
        current = psutil.disk_io_counters()

        if self._last_disk is None or self._last_disk_ts is None:
            self._last_disk = current
            self._last_disk_ts = now
            return 0.0, 0.0

        dt = max(0.001, now - self._last_disk_ts)
        read_bps = (current.read_bytes - self._last_disk.read_bytes) / dt
        write_bps = (current.write_bytes - self._last_disk.write_bytes) / dt

        self._last_disk = current
        self._last_disk_ts = now

        return read_bps, write_bps

    def _net_bps(self) -> Tuple[float, float]:
        now = time.monotonic()
        current = psutil.net_io_counters()

        if self._last_net is None or self._last_net_ts is None:
            self._last_net = current
            self._last_net_ts = now
            return 0.0, 0.0

        dt = max(0.001, now - self._last_net_ts)
        recv_bps = (current.bytes_recv - self._last_net.bytes_recv) / dt
        sent_bps = (current.bytes_sent - self._last_net.bytes_sent) / dt

        self._last_net = current
        self._last_net_ts = now
        return recv_bps, sent_bps

    def _process_metrics(self) -> Dict[str, object]:
        with self._pid_lock:
            proc = self._target_proc
            pid = self._target_pid

        if proc is None or pid is None:
            return {
                "pid": None,
                "cpu_percent": 0.0,
                "rss_mb": 0.0,
                "vms_mb": 0.0,
                "read_bps": 0.0,
                "write_bps": 0.0,
                "children": 0,
            }

        try:
            cpu_percent = proc.cpu_percent(interval=None)
            mem = proc.memory_info()
            children = 0
            try:
                children = len(proc.children(recursive=True))
            except Exception:
                children = 0

            # IO por processo nem sempre disponível em Windows para certos processos
            read_bps = 0.0
            write_bps = 0.0
            try:
                now = time.monotonic()
                io = proc.io_counters()
                if self._last_proc_io is None or self._last_proc_io_ts is None:
                    self._last_proc_io = io
                    self._last_proc_io_ts = now
                else:
                    dt = max(0.001, now - self._last_proc_io_ts)
                    read_bps = (io.read_bytes - self._last_proc_io.read_bytes) / dt
                    write_bps = (io.write_bytes - self._last_proc_io.write_bytes) / dt
                    self._last_proc_io = io
                    self._last_proc_io_ts = now
            except Exception:
                pass

            return {
                "pid": pid,
                "cpu_percent": round(cpu_percent, 2),
                "rss_mb": round(mem.rss / 1024 / 1024, 2),
                "vms_mb": round(mem.vms / 1024 / 1024, 2),
                "read_bps": round(read_bps, 2),
                "write_bps": round(write_bps, 2),
                "children": children,
            }
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            return {
                "pid": pid,
                "cpu_percent": 0.0,
                "rss_mb": 0.0,
                "vms_mb": 0.0,
                "read_bps": 0.0,
                "write_bps": 0.0,
                "children": 0,
            }

    def _log_top_processes(self) -> None:
        try:
            procs = []
            for p in psutil.process_iter(attrs=["pid", "name", "username"]):
                try:
                    p.cpu_percent(interval=None)
                    procs.append(p)
                except Exception:
                    continue

            time.sleep(0.1)
            scored = []
            for p in procs:
                try:
                    cpu = p.cpu_percent(interval=None)
                    mem = p.memory_info().rss / 1024 / 1024
                    scored.append((cpu, mem, p.info.get("pid"), p.info.get("name")))
                except Exception:
                    continue

            scored.sort(key=lambda t: (t[0], t[1]), reverse=True)
            top = scored[: self._cfg.top_processes_count]
            if top:
                logger.info(
                    "[resource-monitor] top-procs: "
                    + ", ".join([f"{name}(pid={pid},cpu={cpu:.1f}%,rss={mem:.0f}MB)" for cpu, mem, pid, name in top])
                )
        except Exception:
            # não falhar por causa disso
            return
