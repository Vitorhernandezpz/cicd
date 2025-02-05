import os, zipfile as z
import shutil

#Método para criação de diretório
def createFolder(source):
    if not os.path.exists(source):
        os.system('mkdir ' + source)


#Método para realizar cópia de arquivos
def copyFile(src, dest):
    temp = ''
    resp = False
    if os.path.isfile(src):
        temp = shutil.copy(src, dest)
    name_file = os.path.basename(src)
    destiny_name_file = os.path.basename(temp)

    if destiny_name_file == name_file:
        resp = True
        return resp
    else:
        return resp

def copyFolder(src, dest):
    if os.path.exists(src):
        shutil.copytree(src, dest)

#Método para mover arquivo
def moveFile(src, dest):
    os.system('move /y ' + src + ' ' + dest)


#Método para excluir arquivo
def deleteFile(src):
    os.remove(src)


#Método para remover arquivos diferentes do que se deseja manter
#Dado que seja feita varredura em um diretório
def removeFiles_1(listFiles, sourceFile, nameFile):
    #Varre a lista de arquivos encontrados
    if not listFiles:
        return
    else:
        for i in listFiles:
            file = sourceFile + '\\' + i
            if (os.path.isfile(file)):
                #Exclui todos os arquivos que sejam diferentes do que se deseja manter
                if (i != nameFile):
                    deleteFile(file)
                    file = ''


#Método para remover arquivos de um diretório raíz
#Dado que seja feita varredura em um diretório
def removeFiles_2(listFiles, sourceFile):
    #Varre a lista de arquivos encontrados
    if not listFiles:
        return
    else:
        for i in listFiles:
            file = sourceFile + '\\' + i
            if (os.path.isfile(file)):
                deleteFile(file)
                file = ''


#Método responsável por excluir pasta e seu conteúdo
def deleteFolder(folder):
    try:
        #Remove o diretório raíz e seus filhos
        if (os.path.exists(folder)):
            shutil.rmtree(folder)
        else:
            return
    except:
        print('O diretório informado não foi localizado')


#Método para extração de arquivos .zip
#Ex path: path_to_file/file.zip
def extractFiles(src, dest):
    #Abre o arquivo em modo leitura
    zf = z.ZipFile(src, 'r')

    #Extrai o conteúdo do arquivo para o local informado
    zf.extractall(dest)

    #fecha o arquivo
    zf.close()


#Método responsável pela leitura de arquivos
def readIni(src):
    lsTemp = []

    #Abre arquivo em modo leitura
    with open(src,'r') as f:
        file = f.read()

    #Varre o arquivo e adiciona seu conteúdo em uma lista
    for line in file.splitlines():
        lsTemp.append(line)

    return lsTemp


#Método que retorna a lista de arquivos que se encontram no diretório
def listFiles(source):
    lsTemp = []
    lsFiles = []

    #Varre o diretório listando os arquivos contidos nele e adiciona os nomes em uma lista temporária
    for _, _, file in os.walk(source):
        lsTemp.append(file)

    #Limpeza de lista
    for l in lsTemp[0]:
        lsFiles.append(l)

    return lsFiles


# encontra a string retornando o índice da mesma em inteiro
def findString(path, string):
    with open(path, 'r') as f:
        text = f.readlines()
    for i in text:
        if string in i:
            return int(text.index(i))


#Altera uma linha específica, a partir do indice
def updateLine(path,index,new_line):
    with open(path,'r') as f:
        text = f.readlines()
    with open(path,'w') as f:
        for i in text:
            if text.index(i) == index:
                f.write(new_line+'\n')
            else:
                f.write(i)


# Insere a linha informando o caminho do arquivo, o índice da linha e a nova string
def insertLine(path, index_line, new_line):
    with open(path, 'r') as f:
        text = f.readlines()
    with open(path, 'w') as f:
        for i in text:
            line = int(text.index(i))
            if line == index_line:
                text.insert(index_line, new_line)
                f.write(new_line + '\n')
            else:
                f.write(i)


# Exclui a linha informando o caminho do arquivo, o número da line e a nova string
def removeLine_index(path, index):
    with open(path, 'r') as f:
        text = f.readlines()
    with open(path, 'w') as f:
        for i in text:
            if text.index(i) != index:
                f.write(i)