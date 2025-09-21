import os
from selenium.webdriver.common.by import By
from undetected_chromedriver import Chrome
import pandas as pd
from datetime import datetime
import configparser



driver = Chrome()
driver.set_page_load_timeout(30)
# driver.implicitly_wait(30)
driver.set_script_timeout(30)
config = configparser.ConfigParser()



# Declarar variaveis gerais
webSiteMainLink = "https://www.cxtv.com.br"
# siteListOfCategories = ["filmes","seriados","noticias"]
siteListOfCategories = ["cultura","educativos","filmes","noticias","publicos","seriados","variedades"]

fileName = "cxtv"
excelFileName = f'Base{fileName}.xlsx'
sheet_name = 'Sheet1'

m3uFileName = f'{fileName}.m3u'

refuseChannelNameContains = ["Runtime","Stingray"]
refuseChannelCountryContains = ["Turquia","Itália","Alemanha","Angola","Catar","França","Holanda","Israel","Romênia","Rússia","Afeganistão","África do Sul","Albânia","Andorra","Azerbaidjão","Bangladesh","Bélgica","Bielo-Rússia","Bósnia e Herzegóvina","Bulgária","Camarões","Chipre","Coréia do Sul","Costa do Marfim","Dinamarca","Emirados Árabes Unidos","Estônia","Etiópia","Gana","Grécia","Guiné Equatorial","Haiti","Hong Kong","Hungria","Índia","Indonésia","Irã","Iraque","Líbano","Lituânia","Luxemburgo","Marrocos","Moldávia","Mônaco","Mongólia","Nepal","Nigéria","Palestina","Paquistão","Polônia","Quênia","Rep. Dem. do Congo","República Tcheca","Singapura","Sri Lanka","Suíça","Taiwan","Ucrânia","Uganda","Vietnã"]


#methods
def create_m3u_file():
    received_list = excel_to_list()

    file = open(m3uFileName, "a")

    with open(m3uFileName, 'r') as foundFile:
        hasContent = foundFile.read() #verify if found file has any content

    if (not hasContent):
        file.write('#EXTM3U\n') # if found file has no content, so add the header

    for item in received_list:
        notInsertChannel = False;

        if (item["M3U8"] != 'none'):

            if (item["SiteDisabled"] == True):
                notInsertChannel = True;
            
            if (item["NotWorking"] == True):
                notInsertChannel = True;
            
            if (item["DeleteIt"] == True):
                notInsertChannel = True;
            
            if (item["NotIncludeOnM3uFile"] == True):
                notInsertChannel = True;
            
            if (notInsertChannel == False):
                file.write(f'#EXTINF:-1,{item["DisplayedChannelName"]}: {item["Type"]}: {item["Country"]}\n') #adicionando o conteudo ao arquivo
                file.write(f'{item["M3U8"]}\n') #adicionando o conteudo ao arquivo
        else:
            print(f'{item["Type"]}: M3U8 channel refused {item["ChannelName"]}, because M3U8 content is {item["M3U8"]}')
                        
    file.close()


def create_excel_file(received_list):  
    
    df = pd.DataFrame(received_list)
    # Escrever o DataFrame no novo arquivo Excel
    df.to_excel(excelFileName, index=False)

def cleanString(stringValue):
    stringValue = stringValue.replace('-', '')
    stringValue = stringValue.replace('  ', ' ')
    return stringValue
    # return re.sub('[^a-zA-Z0-9 \\\]','',stringValue)


def collectChannel(link,receivedCategory):
    addedChannels = 0
    driver.get(link)
    channels = driver.find_elements(By.CLASS_NAME,'m-b-20')
    for channel in channels:
        refuse = False
        receivedChannelLink = channel.get_attribute('href')
        if(receivedChannelLink is not None):
            
            disabledChannel = False
            notAvailableChannel = channel.find_elements(By.CLASS_NAME,'fora-do-ar')
            if (len(notAvailableChannel) > 0):
                refuse = True
                disabledChannel = True

            receivedChannelName = channel.find_element(By.TAG_NAME,'h4').text
            for word in receivedChannelName.split():
                if any(s.casefold() == word.casefold() for s in refuseChannelNameContains): #função lambda em python para case sensitive de ambos os lados da string e também do conteudo da lista
                    refuse = True
            
            displayedChannelName = cleanString(receivedChannelName)


            receivedChannelCountry = channel.find_element(By.CLASS_NAME,'flag').get_attribute('alt')
            for word in receivedChannelCountry.split():
                if any(s.casefold() == word.casefold() for s in refuseChannelCountryContains): #função lambda em python para case sensitive de ambos os lados da string e também do conteudo da lista
                    refuse = True

            # receivedChannelType = channel.find_element(By.TAG_NAME,'span').text
            receivedChannelType = receivedCategory

            channelDictionary = {"Link": receivedChannelLink,"M3U8" : "none","ChannelName" : receivedChannelName,"DisplayedChannelName" : displayedChannelName,"Country" : receivedChannelCountry,"Type" : receivedChannelType,"SiteDisabled" : disabledChannel,"AddedDate" : datetime.now()}
            
            if (refuse == False):
                if (find_Item_in_List(channelDictionary,"ChannelName")== False):
                    baseList.append(channelDictionary)
                    addedChannels = addedChannels + 1 
                    print(f'{receivedCategory}: Adicionado a lista o canal {channelDictionary}')  

    print(f'{receivedCategory}: Adicionados {addedChannels} canais a listagem')   

    return channels

def excel_to_list():
    
    baseList = []

    if os.path.isfile(excelFileName):

        # Read the Excel file into a DataFrame
        df = pd.read_excel(excelFileName, sheet_name)

        # Convert the DataFrame to a list of dictionaries
        # Each dictionary corresponds to a row in the Excel sheet
        data_list = df.to_dict(orient='records')
        return data_list
    else:
        return baseList
    


def find_Item_in_List(receivedDictionary,fieldName):
    foundOnList = False
    for channel in baseList:
        if channel.get(fieldName).casefold() == receivedDictionary[fieldName].casefold():
            foundOnList = True
    return foundOnList


def updateAlreadyCollectedChannelType(receivedSiteCategory):
    alredy_collected_channel_category_list = getAlredyCollectedChannelCategory()
    if (receivedSiteCategory  not in alredy_collected_channel_category_list):
        alredy_collected_channel_category_list = alredy_collected_channel_category_list + receivedSiteCategory + ","
        config["Executed"] = {"alredy_collected_channel_category_list": alredy_collected_channel_category_list}
        with open("config.ini", 'w') as configfile:
            config.write(configfile)
    else:
        print(f'Found {receivedSiteCategory} in the list')
    
def getAlredyCollectedChannelCategory():
    config.read("config.ini")
    alredy_collected_channel_category_list = config.get("Executed","alredy_collected_channel_category_list")
    return alredy_collected_channel_category_list

def isChannelCategoryAlredyCollected(receivedSiteCategory):
    alredy_collected_channel_category_list = getAlredyCollectedChannelCategory()
    if (receivedSiteCategory  in alredy_collected_channel_category_list):
        return True
    else:
        return False
    
def correctChannelDisplayName():
    
    baseList = excel_to_list()
    for item in baseList:
        item["DisplayedChannelName"] = cleanString(item["ChannelName"])

    create_excel_file(baseList)



# Whole site scrapping starts in here
for siteCategory in siteListOfCategories:

    if (isChannelCategoryAlredyCollected(siteCategory)== False):
        print(f'********** Started scrapping for category {siteCategory} at {datetime.now()} ******************')

        baseList = excel_to_list()

        # Pega os itens da primeira pagina
        urlFirstPage = f'{webSiteMainLink}/tv/categorias/{siteCategory}'
        collectChannel(urlFirstPage,siteCategory)

        # Pega os itens da segunda pagina em diante 
        counter = 1
        foundUrl = True
        while foundUrl:
            urlNextPages = f'{webSiteMainLink}/data/tv_cat_list_load.php?caturl={siteCategory}&short=mo&next={counter}'
            returnChannels = collectChannel(urlNextPages,siteCategory)
            if (len(returnChannels) > 0):
                counter = counter + 1
            else:
                foundUrl = False

        # Entra em cada pagina e pega os links e os dados
        
        for item in baseList:
            try:
                if (item["Type"].casefold() == siteCategory.casefold()):
                    url = item["Link"]
                    print(f'{item["Type"]}: received a new url {url}')
                    driver.get(url)
                    print(f'{item["Type"]}: got inside the new url {url}')
                    try:
                        m3u8Link = driver.find_element(By.TAG_NAME,'source').get_attribute('src')
                    except:
                        m3u8Link = 'none'    
                    item['M3U8'] = m3u8Link

                    #Existe uma uma frase 'vjs-controls-disabled' dentro da class "video-js" que indica se o canal esta disabled ou enabled
                    try:
                        dataSetupDiv = driver.find_element(By.CLASS_NAME,"video-js").get_attribute("outerHTML")
                        if ('vjs-controls-disabled'  in dataSetupDiv):
                            item['SiteDisabled'] = True
                        else:
                            item['SiteDisabled'] = False
                    except:
                        item['SiteDisabled'] = True
                    
                    print(f'{siteCategory}: coletado items do canal {item["ChannelName"]}')
                # else:
                    # print(f'a categoria deste item é: {item["Type"]}')
            except Exception as e:
                print("Exception found")
                # print(f'{siteCategory}: the exception is {e}')
        print(f'********** Finished scrapping for category {siteCategory} at {datetime.now()} ******************')
        create_excel_file(baseList)
        updateAlreadyCollectedChannelType(siteCategory)
    
correctChannelDisplayName()
create_m3u_file()
