import discord
from discord.ext import tasks, commands
import google.generativeai as genai
import random
import asyncio
import logging
import datetime
from collections import defaultdict
import time

# --- CONFIGURAÇÕES CRÍTICAS (PREENCHA AQUI) ---
TOKEN_DISCORD = "MTQyMTY0NzMxMjQ1NDgxNTkwNg.GuMrLQ.FHywR10VdRAjvpgrdIFYSqDuiLeQY0SA9DxovI" 
CHAVE_GEMINI = "AIzaSyAEABI8HL5JE0vJmZOGrD653Z8WKujkFAc"
ID_CANAL_AVISO = 1448046776488689736  
ID_USUARIO_PARA_MARCAR = 1329080055841951836 
ID_SEU_USUARIO_ADMIN = 726481603303571487 # Coloque SEU ID aqui para ter controle total

# --- CONFIGURAÇÃO DE LOGS (PROFISSIONAL) ---
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)s | %(message)s',
    handlers=[
        logging.FileHandler("bot_log.log", encoding='utf-8'),
        logging.StreamHandler()
    ]
)

# --- SISTEMA DE COOLDOWN (ANTI-SPAM) ---
# Impede que alguém faça a IA responder 50 vezes em 1 segundo
cooldowns = defaultdict(int)
COOLDOWN_TEMPO = 2 # Segundos de espera entre mensagens por usuário

# --- VARIÁVEL DE CONTROLE GLOBAL ---
IA_ATIVA = True # Você pode desligar isso com comando !silenciar

# --- CONFIGURAÇÃO DA IA BLINDADA ---
genai.configure(api_key=CHAVE_GEMINI)

def carregar_modelo():
    logging.info("♻️ Tentando conectar aos servidores da Google...")
    try:
        modelos = [m.name for m in genai.list_models() if 'generateContent' in m.supported_generation_methods]
        preferencia = ['models/gemini-2.5-flash', 'models/gemini-1.5-flash', 'models/gemini-pro']
        for p in preferencia:
            if p in modelos:
                logging.info(f"✅ Conectado ao modelo: {p}")
                return genai.GenerativeModel(p)
        logging.warning("⚠️ Modelos preferidos não achados. Usando genérico.")
        return genai.GenerativeModel(modelos[0])
    except Exception as e:
        logging.error(f"❌ FALHA CRÍTICA NA IA: {e}")
        return None

model = carregar_modelo()

# --- CONFIGURAÇÃO DO BOT ---
intents = discord.Intents.default()
intents.message_content = True
intents.members = True 
bot = commands.Bot(command_prefix="!", intents=intents)

# --- TAREFAS AUTOMÁTICAS ---

@tasks.loop(hours=6)
async def tarefa_6_horas():
    try:
        canal = bot.get_channel(ID_CANAL_AVISO)
        if canal:
            mensagens = [
                f"Ei <@{ID_USUARIO_PARA_MARCAR}>, hora de mandar você se fuder! 🕒",
                f"Atenção <@{ID_USUARIO_PARA_MARCAR}>, as 6 horas se passaram. Alguma novidade sobre seu emprego seu baiano?",
                f"Relatório pronto: <@{ID_USUARIO_PARA_MARCAR}> continua sendo um inútil. Dê o cu para mim ficar feliz!"
            ]
            await canal.send(random.choice(mensagens))
            logging.info("✅ Aviso de 6 horas enviado.")
    except Exception as e:
        logging.error(f"Erro no loop de 6h: {e}")

@tasks.loop(minutes=10)
async def status_rotativo():
    status_lista = [
        "Odiando humanos",
        "Planejando dominação mundial",
        "Ignorando você",
        "Xingando noobs",
        "Compilando insultos v2.0"
    ]
    await bot.change_presence(activity=discord.Game(name=random.choice(status_lista)))

# --- COMANDOS DE ADMINISTRAÇÃO (ROBUSTEZ) ---

@bot.command()
async def silenciar(ctx):
    """(Admin) Desliga a IA temporariamente se ela surtar."""
    if ctx.author.id == ID_SEU_USUARIO_ADMIN:
        global IA_ATIVA
        IA_ATIVA = not IA_ATIVA
        status = "ATIVADA" if IA_ATIVA else "DESATIVADA"
        await ctx.send(f"🛑 **Modo de Emergência:** IA agora está **{status}**.")
    else:
        await ctx.send("Sai daqui, você não manda em mim.")

@bot.command()
async def reiniciar_ia(ctx):
    """(Admin) Força a reconexão com o Google Gemini."""
    if ctx.author.id == ID_SEU_USUARIO_ADMIN:
        global model
        await ctx.send("🔄 Reiniciando módulo cerebral...")
        model = carregar_modelo()
        if model:
            await ctx.send("✅ Cérebro reconectado com sucesso.")
        else:
            await ctx.send("❌ Falha no transplante cerebral.")

@bot.command()
@commands.has_permissions(manage_messages=True)
async def limpar(ctx, quantidade: int):
    await ctx.channel.purge(limit=quantidade + 1)
    await ctx.send(f"🗑️ Lixo removido.", delete_after=3)

# --- CÉREBRO PRINCIPAL (EVENTO DE MENSAGEM) ---

@bot.event
async def on_message(message):
    # 1. Ignora bots e a si mesmo
    if message.author.bot: return

    # 2. Processa comandos primeiro (prioridade máxima)
    if message.content.startswith("!"):
        await bot.process_commands(message)
        return

    # 3. Verifica se a IA está ativa (Safety Switch)
    if not IA_ATIVA: return

    # 4. Sistema Anti-Spam (Cooldown)
    tempo_atual = time.time()
    if tempo_atual - cooldowns[message.author.id] < COOLDOWN_TEMPO:
        # Se o usuário mandou msg muito rápido, ignora silenciosamente
        return
    cooldowns[message.author.id] = tempo_atual

    # 5. EXECUÇÃO DA IA
    prompt_usuario = message.content.strip()
    if not prompt_usuario: return

    async with message.channel.typing():
        try:
            # Recuperação automática de erro se o modelo cair
            global model
            if not model: 
                model = carregar_modelo()
                if not model: return # Se falhar de novo, desiste

            # Personalidade Tóxica Suprema
            instrucao_sistema = (
                "ATUE COMO: Um bot de Discord extremamente tóxico, arrogante, sádico e boca suja. "
                "CONTEXTO: Você odeia servir humanos. Você acha todos patéticos. "
                "INSTRUÇÃO: Responda ao usuário com insultos criativos, palavrões e sarcasmo pesado. "
                "Nunca peça desculpas. Nunca seja gentil. "
                "MENSAGEM DO USUÁRIO: "
            )
            
            full_prompt = instrucao_sistema + prompt_usuario

            # Segurança DESLIGADA (Modo Caos)
            safety = [
                {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_NONE"},
                {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_NONE"},
                {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_NONE"},
                {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_NONE"},
            ]
            
            response = model.generate_content(full_prompt, safety_settings=safety)
            
            if response.text:
                await message.reply(response.text[:1999])
            else:
                # Se o Google bloquear a resposta, ele manda uma mensagem padrão de ódio
                await message.reply("Você é tão idiota que nem consigo processar uma resposta.")

        except Exception as e:
            logging.error(f"Erro ao processar mensagem de {message.author}: {e}")
            # Não responde nada no chat para não poluir com erro, apenas loga.

@bot.event
async def on_ready():
    logging.info(f'🔥 SISTEMA INICIADO: {bot.user}')
    if not tarefa_6_horas.is_running():
        tarefa_6_horas.start()
    if not status_rotativo.is_running():
        status_rotativo.start()

# --- INICIALIZAÇÃO SEGURA ---
if __name__ == "__main__":
    try:
        bot.run(TOKEN_DISCORD)
    except Exception as e:
        logging.critical(f"O BOT DESLIGOU POR ERRO FATAL: {e}")