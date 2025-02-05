import os
from Data_Manipulation import readIni
import Send_Mail as sm


#Método responsável por startar os serviços GKO
def startSrvGko(service):
    response = False

    # Executa o comando para inicializar o serviço e captura o retorno do console
    log_start = 'C:\Temp_log_jenkins\log_start_' + service + '.txt'
    os.system('sc start ' + service + ' /datavirtual:999944434 > ' + log_start)

    # Abre o log capturado
    with open(log_start, 'r') as f:
        file = f.read()

    # Iteração no log verificando a informação de inicialização do serviço
    for line in file.splitlines():
        temp = line
        if 'START_PENDING' in temp:
            response = True
            break

    return response


#Método responsável por interromper os serviços GKO
def stopSrvGko(service):
    response = False

    #Executa o comando para interromper o serviço e captura o retorno do console
    log_stop = 'C:\Temp_log_jenkins\log_stop_' + service + '.txt'
    os.system('sc stop ' + service + ' > ' + log_stop)

    #Abre o log capturado
    with open(log_stop, 'r') as f:
        file = f.read()

    #Iteração no log verificando a informação de interrupção do serviço
    for line in file.splitlines():
        temp = line
        if 'STOP_PENDING' in temp:
            response = True
            break

    return response


#Método responsável por iniciar os serviços do IIS
def startIis():
    response = False

    #Executa o comando para inicializar o serviço e captura o retorno do console
    log_start = 'C:\Temp_log_jenkins\log_start_iis.txt'

    os.system('iisreset/start > ' + log_start)

    #Abre o log capturado
    with open(log_start, 'r') as f:
        file = f.read()

    #Iteração no log verificando a informação de inicialização do serviço
    for line in file.splitlines():
        temp = line
        if 'iniciado' in temp:
            response = True
            break

    return response


def stopIis():
    response = False

    # Executa o comando para interromper o serviço e captura o retorno do console
    log_stop = 'C:\Temp_log_jenkins\log_stop_iis.txt'

    os.system('iisreset/stop > ' + log_stop)

    # Abre o log capturado
    with open(log_stop, 'r') as f:
        file = f.read()

    # Iteração no log verificando a informação de interrupção do serviço
    for line in file.splitlines():
        temp = line
        if 'parado' in temp:
            response = True
            break

    return response


#Método responsável por checar o status dos serviços listados no arquivo .ini
def statusService(enviroment, services_ini, version):
    #Armazena as informações lidas do arquivo .ini
    listServices = readIni(services_ini)
    lstStatus = []
    status = ''
    name = ''

    #Iteração sobre os serviços
    for l in listServices:
        service = l

        log = 'C:\Temp_log_jenkins\log' + service + '.txt'

        #Executa o comando responsável por capturar as informações do nome e status do serviço
        os.system('wmic service get name,state | findstr ' + service + ' > ' + log)

        file = open(log, 'r')

        #Checa as informações de cada serviço e adiciona em uma lista
        for line in file:
            temp = line.split()
            for i in temp:
                if 'SCF' in i:
                    name = i
                    if enviroment == 'qa_hml':
                        if 'Vr' + version + '_qa_hml' in name:
                            lstStatus.append(name)
                    elif enviroment == 'sup_hml':
                        if 'Vr' + version + '_sup_hml' in name:
                            lstStatus.append(name)

                if 'Running' in i:
                    if enviroment == 'qa_hml':
                        if 'Vr' + version + '_qa_hml' in name:
                            status = i
                    elif enviroment == 'sup_hml':
                        if 'Vr' + version + '_sup_hml' in name:
                            status = i

                if 'Stopped' in i:
                    if enviroment == 'qa_hml':
                        if 'Vr' + version + '_qa_hml' in name:
                            status = i
                    elif enviroment == 'sup_hml':
                        if 'Vr' + version + '_sup_hml' in name:
                            status = i

                if status != '':
                    lstStatus.append(status)
                    status = ''

        file.close()

    #criação de um dicionário : estrutura similar ao JSON (chave:valor)
    it_lstStatus = iter(lstStatus)
    services_status = dict(zip(it_lstStatus, it_lstStatus))
    #services_status = {lstStatus[i]: lstStatus[i + 1] for i in range(0, len(lstStatus), 2)}
    return services_status


#Método responsável por disparar informações de falha nas operações de interrupção e inicialização dos serviços
def failExecute(fail_operation, action, enviroment):
    fail = 'C:\Temp_log_jenkins\\fail_service.txt'

    file = open(fail, 'w')

    for i in fail_operation:
        file.write(i + '\n')

    file.close()

    sm.emailFailService(fail, action, enviroment)


#Método responsável por verificar qual ação será realizada (start/stop)
def startVerification(expected_action, action, enviroment, services_ini, version):
    # Status inicial do(s) serviço(s) GKO
    start_verify = statusService(enviroment, services_ini, version)

    #Verificação dos serviços que estão Em Execução para que possam ser interrompidos
    for i in start_verify:
        temp = start_verify[i]

        if action == 'start':
            if temp == expected_action:
                print(i + ' - Está parado')
                print('Startando serviço: ' + i)
                startSrvGko(i)
            else:
                print(i + ' - Está em execução')

        if action == 'stop':
            if temp == expected_action:
                print(i + ' -  Está em execução')
                print('Interrompendo serviço: ' + i)
                stopSrvGko(i)
            else:
                print(i + ' - Está parado' )


#Método responsável por confirmar se a acão de (start/stop) foi realizada
def endVerification(action, current_status, enviroment, services_ini, version):
    resp = False
    # Verificação final dos serviços
    end_verify = statusService(enviroment, services_ini, version)

    count = 0
    fail_execute = []

    # Verifica se realmente os serviços foram interrompidos
    for i in end_verify:
        temp = end_verify[i]

        if temp != current_status:
            count = count + 1
            fail_execute.append(i)

    if count > 0:
        # Falha na operação de 1 ou mais serviços
        failExecute(fail_execute, action, enviroment)
    else:
        # Operação realizada com sucesso
        sm.emailSuccessfulStopStartService(action, enviroment, version)
        resp = True
        return resp

    return resp


#Método responsável por controlar as operações realizadas
def controllerService(action, enviroment, services_ini, version):
    resp = False
    check_verification = False
    #Verifica qual ação será realizada através de parâmetro
    if action == 'stop':
        startVerification('Running', action, enviroment, services_ini, version)
        check_verification = endVerification(action, 'Stopped', enviroment, services_ini, version)
        if check_verification:
            resp = True
            return resp

    # Verifica qual ação será realizada através de parâmetro
    elif action == 'start':
        startVerification('Stopped', action, enviroment, services_ini, version)
        check_verification = endVerification(action, 'Running', enviroment, services_ini, version)
        if check_verification:
            resp = True
            return resp

    return resp