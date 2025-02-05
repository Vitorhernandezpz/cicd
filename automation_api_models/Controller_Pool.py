import os
import Send_Mail as sm


#Método responsável por parar o pool informado
def stopPool(name):
    response = False
    logStop = 'C:\Temp_log_jenkins\logStop.txt'

    #Comando para interromper o pool
    os.system('%SYSTEMROOT%\System32\inetsrv\\appcmd stop apppool /apppool.name:' + name + ' > ' + logStop)

    #Lendo o arquivo de log
    with open(logStop, 'r') as f:
        file = f.read()

    if 'parado' in file:
        response = True

    return response


#Método responsável por iniciar o pool informado
def startPool(name):
    response = False
    logStart = 'C:\Temp_log_jenkins\logStart.txt'

    #Comando para iniciar o pool
    os.system('%SYSTEMROOT%\System32\inetsrv\\appcmd start apppool /apppool.name:' + name + ' > ' + logStart)

    #Lendo o arquivo de log
    with open(logStart, 'r') as f:
        file = f.read()

    if 'iniciado' in file:
        response = True

    return response


def recyclePool(name):
    response = False
    logRecycle = 'C:\Temp_log_jenkins\logStop.txt'

    #Comando para reciclar o pool
    os.system('%SYSTEMROOT%\System32\inetsrv\\appcmd recycle apppool /apppool.name:' + name + ' > ' + logRecycle)

    #Lendo arquivo de log
    with open(logRecycle, 'r') as f:
        file = f.read()

    if 'reciclado' in file:
        response = True

    return response


#Método responsável por verificar e retornar o status do pool
def statusPool(name):
    response = ''
    logStatus = 'C:\Temp_log_jenkins\logStatusPool.txt'

    #Comando para informar o status do pool informado
    os.system('%SYSTEMROOT%\System32\inetsrv\\appcmd list apppool /apppool.name:' + name + ' > ' + logStatus)

    #Lendo arquivo de log
    with open(logStatus, 'r') as f:
        file = f.read()

    if 'Started' in file:
        response = 'Started'

    elif 'Stopped':
        response = 'Stopped'

    return response


#Método responsável por notificar por email caso não seja possível executar as ações de parar/iniciar o pool
def failPool(fail_operation, action):
    fail = 'C:\Temp_log_jenkins\\fail_pool.txt'

    file = open(fail, 'w')

    for i in fail_operation:
        file.write(i + '\n')

    file.close()

    sm.emailFailPool(fail, action)


#Método responsável por executar as ações informadas
def executeActionPool(expected_action, action, pool, enviroment):
    if action == 'start':
        #Captura o status do pool
        resp_status_pool = statusPool(pool)

        #Verifica se o status é igual a Stopped, se for, inicia o pool
        if resp_status_pool == expected_action:
            print(pool + ' - Está parado')
            print('Startando pool: ' + pool)
            startPool(pool)
            resp_temp = statusPool(pool)

            #Reciclando pool
            if resp_temp == 'Started':
                sm.emailSuccessfulStopStartPool(action, enviroment)
                print('Reciclando pool: ' + pool)
                recyclePool(pool)
        else:
            print(pool + ' - Está em execução')

    if action == 'stop':
        #Captura o status do pool
        resp_status_pool = statusPool(pool)

        # Verifica se o status é igual a Started, se for, interrompe a execução do pool
        if resp_status_pool == expected_action:
            print(pool + ' -  Está em execução')
            print('interrompendo pool: ' + pool)
            stopPool(pool)
            sm.emailSuccessfulStopStartPool(action, enviroment)
        else:
            print(pool + ' - Está parado')


#Método responsável por checar a verificação do status do pool ao iniciar o processo
def startVerificationPool(expected_action, action, enviroment, pools_ini):
    #Status inicial do(s) serviço(s) de aplicativos
    resp_status_pool = ''
    with open(pools_ini, 'r') as f:
        file = f.read()
    try:
        if enviroment == 'qa_hml':
            for pool in file.splitlines():
                if 'qa_hml' in pool:
                    executeActionPool(expected_action, action, pool, enviroment)
        elif enviroment == 'sup_hml':
            for pool in file.splitlines():
                if 'sup_hml' in pool:
                    executeActionPool(expected_action, action, pool, enviroment)

    except:
        print('Não foi possível executar a ação de: ' + action + ' para 1 ou mais pool(s)')


#Método responsável por verificar o status do pool ao finalizar o processo
def endVerificationPool(current_status_pool, action, enviroment, pools_ini):
    # Status final pool
    count_pool = 0
    fail_pool = []

    resp_status_pool = ''
    with open(pools_ini, 'r') as f:
        file = f.read()


    if enviroment == 'qa_hml':
        for i in file.splitlines():
            if 'qa_hml' in i:
                #Captura o status do pool
                resp_status_pool = statusPool(i)

                # Verifica se o status capturado está igual ao status da ação executada
                if resp_status_pool != current_status_pool:
                    count_pool = count_pool + 1
                    fail_pool.append(i)

    elif enviroment == 'sup_hml':
        for i in file.splitlines():
            if 'sup_hml' in i:
                #Captura o status do pool
                resp_status_pool = statusPool(i)

                # Verifica se o status capturado está igual ao status da ação executada
                if resp_status_pool != current_status_pool:
                    count_pool = count_pool + 1
                    fail_pool.append(i)

    if count_pool > 0:
        # Falha na operação de 1 ou mais pools
        failPool(fail_pool, action)


#Método responsável por controlar os pools
def controllerPools(action, enviroment, pools_ini):
    if action == 'stop':
        startVerificationPool('Started', action,enviroment, pools_ini)
        endVerificationPool('Stopped', action, enviroment, pools_ini)
    elif action == 'start':
        startVerificationPool('Stopped', action,enviroment, pools_ini)
        endVerificationPool('Started', action, enviroment, pools_ini)
    else:
        print('Ação Inválida!')


