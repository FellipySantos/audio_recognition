import mysql.connector
import speech_recognition as sr
from gtts import gTTS
import pygame
import time

# Funções de TTS e STT 
def falar(texto, name):
    filename = name
    tts = gTTS(text=texto, lang="pt-br")
    tts.save(filename)
    pygame.mixer.init()
    pygame.mixer.music.load(filename)
    pygame.mixer.music.play()
    while pygame.mixer.music.get_busy():
        time.sleep(0.1)

def ouvir():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print("Pode falar...")
        audio = r.listen(source)
    try:
        texto = r.recognize_google(audio, language="pt-BR")
        print("Você disse:", texto)
        return texto.lower()
    except sr.UnknownValueError:
        return None
    except sr.RequestError:
        return None

# Conversão de palavras para números 
mapa_numeros = {
    "zero": "0", "um": "1", "uma": "1", "dois": "2", "duas": "2",
    "três": "3", "tres": "3", "quatro": "4", "cinco": "5",
    "seis": "6", "meia": "6", "sete": "7", "oito": "8", "nove": "9",
    "xis": "X", "x": "X"
}
mapa_numeros_inverso = {
    "0": "zero", "1": "um", "2": "dois", "3": "três", "4": "quatro",
    "5": "cinco", "6": "seis", "7": "sete", "8": "oito", "9": "nove",
    "X": "xis"
}

def texto_para_numeros(texto):
    if not texto:
        print("erro")
        return None
    
    numeros = []
    for palavra in texto.split():
        if palavra in mapa_numeros:
            numeros.append(mapa_numeros[palavra])
        else:
            temp = ""
            for c in palavra:
                if c.isdigit():
                    temp += c
                elif c.lower() == "x":
                    temp += "X"
            if temp:
                numeros.append(temp)
    documento = "".join(numeros)
    print("Documento convertido:", documento)
    return documento if documento else None

def documento_para_leitura(documento):
    palavras = [mapa_numeros_inverso.get(c, c) for c in documento]
    return " ".join(palavras)

# Conexão com banco MySQL
def buscar_cliente(documento):
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="banco_clientes"
    )
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT nome, saldo FROM clientes WHERE documento = %s", (documento,))
    cliente = cursor.fetchone()
    conn.close()
    return cliente

# Simulando compra internacional
def simular_compra_internacional(taxa_dolar=5.42, iof=0.0638):
    falar("Qual é o valor da compra em dólar?", "fala_valor_dol.mp3")
    valor_falado = ouvir()  
    
    if not valor_falado:
        falar("Não consegui entender o valor. Tente novamente.")
        return None

    try:
        valor_dolar = float(valor_falado.replace(",", "."))
    except ValueError:
        falar("Valor inválido. Tente novamente.")
        return None

    valor_real = valor_dolar * taxa_dolar
    total_iof = valor_real * iof
    total_compra = valor_real + total_iof

    falar(f"O valor da compra em reais é {valor_real:.2f}. ", "fala_valor.mp3")
    falar(f"O IOF é {total_iof:.2f}. ", "fala_iof.mp3")
    falar(f"O total a pagar é {total_compra:.2f} reais.", "fala_total.mp3")

    return total_compra

# Fluxo principal
def main():
    falar("Olá sou da empresa Quantum finance, por favor, diga seu documento para identificação.", "fala_identificacao.mp3")
    doc_falado = ouvir()

    documento = texto_para_numeros(doc_falado)

    cliente = buscar_cliente(documento)

    if not cliente:
        falar("Documento não encontrado no sistema. Encerrando atendimento.", "fala_erro_cliente.mp3")
    else:
        documento = documento_para_leitura(documento)
        falar(f"Olá {cliente['nome']}, seu documento {documento} foi encontrado com sucesso.", "fala_saudacao.mp3")

        while True:
            falar("Por favor, escolha uma opção: Consulta de saldo, Simulação de compra internacional, Falar com atendente ou Sair.", "fala_opcoes.mp3")
            opcao = ouvir()

            if not opcao:
                falar("Desculpe, não entendi. Pode repetir?","fala_erro_opc.mp3")
                continue

            if "saldo" in opcao:
                falar(f"Seu saldo é de {cliente['saldo']} reais.", "fala_saldo.mp3")
            elif "compra" in opcao:
                simular_compra_internacional()
            elif "atendente" in opcao:
                falar("Vou transferir você para um atendente humano. Por favor, aguarde.", "fala_atendimento.mp3")
            elif "sair" in opcao:
                falar("Obrigado por utilizar nosso atendimento. Até logo!", "fala_adeus.mp3")
                break
            else:
                falar("Opção não reconhecida. Tente novamente.", "fala_não_encontrada.mp3")

if __name__ == "__main__":
    main()
