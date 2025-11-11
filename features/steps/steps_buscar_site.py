#bibliotecas e funções
from behave import given, when, then #dado, quando, então
from selenium.webdriver import Edge #navegador edge
from selenium.webdriver.edge.options import Options #opçoes do navegador
from selenium.webdriver.common.by import By #tipos de seletores pra achar coisas
from selenium.webdriver.common.keys import Keys #teclas
import time

def find_first(driver, xpaths, timeout=10, interval=0.5):
    end = time.time() + timeout #tempo limite p/ desistir
    while time.time() < end: #enquanto não passar
        for xp in xpaths: #pra cada xpath
            try:
                elems = driver.find_elements(By.XPATH, xp) 
                if elems: #se encontrou pelo menos um elemento
                    return elems[0] #retorna o primeiro
            except Exception:
                continue #se falhar tenta o próximo
        time.sleep(interval) #espera e tenta novamente
    return None #se n encontrar nada dentro do tempo, volta vazio

#resumo: é pra procurar elementos caçando no meio das xpaths. E xpath é uma linguagem de caminho p/ achar coisa em HTML/XML
#//div -> acha <div>
#//span[@title="blabla"] -> acha <span> com atributo title no valor blabla
#//div[@class='meu-estilo']/button → “procura um button dentro de uma div com aquela classe

@given("que o navegador Microsoft Edge está aberto no WhatsApp Web")
def step_open_whatsapp(context):
    options = Options() #cria as conf do edge
    options.add_argument("--start-maximized") #abre maximizado
    options.add_argument("--disable-blink-features=AutomationControlled") #impede sites detectarem automação
    options.add_experimental_option("excludeSwitches", ["enable-logging"]) #oculta mensagens desnecessárias

    context.driver = Edge(options=options) #abre o navegador com as confs
    context.driver.get("https://web.whatsapp.com/") #abre o zap

    print("⏳ Abrindo WhatsApp Web. Se precisar escanear o QR, faça agora no celular.")
    time.sleep(10) #tempo p/ carregar tudo
    print("🟢 Continuando execução (aumente sleep se a lista de chats ainda não carregou).")

@when('eu pesquisar pelo contato "{contato}"')
def step_search_contact(context, contato):
    driver = context.driver
    print(f"🔎 Procurando contato: {contato!r}")

    # possíveis XPaths para a caixa de busca. Aparentement o zap muda com frequência
    search_xpaths = [
        # tentativas comuns (ordem: mais prováveis primeiro)
        "//div[@contenteditable='true' and @data-tab='3']",
        "//div[@contenteditable='true' and @data-tab='1']",
        "//div[@contenteditable='true' and contains(@class,'copyable-text')]", 
        "//div[@contenteditable='true']"
    ]
    campo_busca = find_first(driver, search_xpaths, timeout=12) #função auxiliar p/ achar caixa de busca
    if not campo_busca:
        raise AssertionError("Não localizei a caixa de busca do WhatsApp Web. Abra o DevTools e inspecione.")
    print("📍 Caixa de busca localizada. Limpando e digitando o nome...")
    campo_busca.click()
    campo_busca.send_keys(Keys.CONTROL, "a")
    campo_busca.send_keys(Keys.DELETE)
    time.sleep(0.3)
    campo_busca.send_keys(contato) #digita o nome >EXATO<
    time.sleep(2) #espera o resultado

    #agora caça o contato pelo atributo title
    contato_xpath_variants = [
        f"//span[@title={repr(contato)}]",  #exato
        f"//div[@role='option']//span[@title={repr(contato)}]",  # alternativa
        f"//div[contains(@class,'_2aBzC')]//span[@title={repr(contato)}]"  #fallback (classes mudam)
    ]
    contato_elem = find_first(driver, contato_xpath_variants, timeout=6)
    if not contato_elem:
        #debug: listar alguns títulos encontrados pra você comparar
        spans = driver.find_elements(By.XPATH, "//span[@title]")
        titles = [s.get_attribute("title") for s in spans[:30]]
        print("⚠️ Contato não encontrado. Alguns titles atuais (primeiros 30):")
        for t in titles:
            print("   -", t)
        raise AssertionError(f"Contato '{contato}' não encontrado. Verifique nome exato (copie o title do DevTools).")
    print("✅ Contato encontrado — clicando...")
    contato_elem.click()
    time.sleep(1.2)

@then('devo enviar a mensagem "{mensagem}"')
def step_send_message(context, mensagem):
    driver = context.driver
    print("✉️ Tentando localizar caixa de mensagem...")

    # possíveis XPaths da caixa de mensagem (vários porque muda)
    msg_xpaths = [
        "//div[@contenteditable='true' and @data-tab='10']",
        "//div[@contenteditable='true' and @data-tab='1']",
        "//div[@contenteditable='true' and @role='textbox']",
        "//div[@contenteditable='true' and contains(@class,'copyable-text')]" ,
        "//div[@contenteditable='true']"
    ]
    caixa_msg = find_first(driver, msg_xpaths, timeout=8)
    if not caixa_msg:
        raise AssertionError("Não encontrei a caixa de mensagem (contenteditable). Inspecione o DOM.")
    caixa_msg.click()
    time.sleep(0.2)
    caixa_msg.send_keys(mensagem)
    time.sleep(0.4)
    caixa_msg.send_keys(Keys.ENTER)
    print(f"✅ Mensagem enviada: {mensagem!r}")
    time.sleep(1)
    context.driver.quit()

#Aparentemente burlar CAPTCHA é mal visto. Dá pra usar um "user-data-dir" pra manter login e diminuir as vezes dessa chatice. Diminiuir comportamentos roboticos e sei lá, investigar API'S
#OBS: sou eu, Grazi, que estou fazendo esses comentários. Olá povo