import discord
import datetime
import re
import sys

# --- CONFIGURAÇÃO ---
TOKEN = 'MTQxMjYwOTQ0MTY1NTgxNjMxNA.Gn-uhR.orDqDR7TKeEMWiRLr1iEPBLe4NAyPHm9j5fJqE' 
# <<< MUDANÇA AQUI: Agora é um set de IDs especiais >>>
USUARIOS_ESPECIAIS_IDS = {1397385688533700632, 1118685485557104661} 

palavras_censuradas = set([
    'aborto', 'arrombado', 'arregaçado', 'arregacado', 'babaca', 'baceta', 'bct', 
    'bicha', 'bilau', 'boceta', 'bocetão', 'bocetinha', 'boquete', 'boquetão', 
    'boquety', 'bosta', 'bostão', 'bostinha', 'bqt', 'buceta', 'buseta', 'busetinha',
    'busetao', 'bosetao', 'cagada', 'cagão', 'caralho', 'cretino', 'cu', 'cuzão', 
    'cuzinho', 'escroto', 'fdp', 'foder', 'fodendo', 'fodi', 'filho da puta', 
    'gozada', 'gozado', 'gozar', 'gozei', 'gozando', 'gosar', 'gosada', 'goso', 
    'gosei', 'imbecil', 'índia', 'índio', 'índios', 'índias', 'kct', 'krl', 'crl', 
    'macaca', 'macaco', 'makaka', 'mamada', 'mamando', 'merda', 'merdão', 'merdinha', 
    'negra', 'negro', 'otário', 'pau', 'pauduro', 'pauzudo', 'pauzão', 'pauzinho', 
    'pica', 'picolé', 'pintão', 'pintudo', 'pintinho', 'piroca', 'pirocão', 'pirocao', 
    'pirocona', 'pirokão', 'piru', 'pirulinho', 'pirulito', 'porra', 'preta', 'preto', 
    'punheta', 'punhetão', 'punhetao', 'punhetinha', 'puta', 'putinha', 'puto', 'putx', 
    'rapariga', 'retardado', 'rola', 'rolona', 'ser comido', 'siririca', 'siriricão', 
    'siriricao', 'suruba', 'surubão', 'surubao', 'transar', 'tranzando', 'vadia', 
    'vadja', 'veado', 'viado', 'vou te comer', 'vsf', 'vsfd', 'vtnc', 'tmnc', 'pnht',
    'xana', 'xaninha', 'xanaquinha', 'xavasca', 'xereca', 'xerereca', 'xibiu', 
    'xibomba', 'xota', 'xotona', 'chotona', 'xoxota', 'xoxotinha', 'gdp',
    'garota de programa', 'crioulo', 'balofa', 'gorda', 'imensa', 'imunda',
    'suicídio', 'smt', 'morre', 'se mata', 'mata', 'metendo', 'comer', 'membro',
    'vergonha', 'vara', 'popota', 'perereca', 'pepeka', 'fdc', 'fds'
])
# --- FIM DA CONFIGURAÇÃO ---

intents = discord.Intents.default()
intents.messages = True
intents.message_content = True
intents.moderation = True

client = discord.Client(intents=intents)

def levenshtein_distance(s1, s2):
    if len(s1) < len(s2):
        return levenshtein_distance(s2, s1)
    if len(s2) == 0:
        return len(s1)
    previous_row = range(len(s2) + 1)
    for i, c1 in enumerate(s1):
        current_row = [i + 1]
        for j, c2 in enumerate(s2):
            insertions = previous_row[j + 1] + 1
            deletions = current_row[j] + 1
            substitutions = previous_row[j] + (c1 != c2)
            current_row.append(min(insertions, deletions, substitutions))
        previous_row = current_row
    return previous_row[-1]

@client.event
async def on_ready():
    print(f'Bot conectado como {client.user}')
    print('------')

@client.event
async def on_message(message):
    if message.author == client.user or not message.guild:
        return

    # <<< MUDANÇA AQUI: Verifica se o autor está no conjunto de IDs especiais >>>
    if message.author.id in USUARIOS_ESPECIAIS_IDS and message.content.strip().lower() == 'bot off':
        print(f"Comando de desligamento recebido por {message.author.name}.")
        await message.channel.send("Desligando... Adeus! 👋")
        await client.close()
        return

    # <<< MUDANÇA AQUI: Verifica se o autor está no conjunto de IDs especiais >>>
    if message.author.id in USUARIOS_ESPECIAIS_IDS and message.content.startswith(';'):
        mensagem_para_enviar = message.content[1:]
        await message.delete()
        if mensagem_para_enviar:
            await message.channel.send(mensagem_para_enviar)
        return

    conteudo_msg = message.content.lower()
    palavras_na_mensagem = re.split(r'[^a-zA-Z0-9]+', conteudo_msg)

    razao_censura = None

    for palavra in palavras_na_mensagem:
        if not palavra:
            continue

        # Regra 1: Verificação de Palavra Exata (para todos os tamanhos)
        if palavra in palavras_censuradas:
            razao_censura = "continha uma palavra proibida"
            break

        # Regras 2 e 3: Apenas para palavras com MAIS de 6 letras
        if len(palavra) > 6:
            for proibida in palavras_censuradas:
                # Regra 3: Verificação de Prefixo (as 5 primeiras letras são iguais)
                if len(proibida) >= 7 and palavra.startswith(proibida[:5]):
                    razao_censura = f"começava com uma sequência de letras proibida (`{proibida[:5]}...`)"
                    break 

                # Regra 2: Verificação de Semelhança (1 letra de diferença)
                if abs(len(palavra) - len(proibida)) <= 1:
                    if levenshtein_distance(palavra, proibida) <= 1:
                        razao_censura = f"era muito parecida com uma palavra proibida (`{proibida}`)"
                        break
        
        if razao_censura: 
            break
    
    if razao_censura:
        try:
            await message.delete()
            membro = message.author
            duracao = datetime.timedelta(seconds=20)
            await membro.timeout(duracao, reason="Uso de palavra não permitida.")
            
            aviso = await message.channel.send(
                f'{membro.mention}, sua mensagem foi removida porque {razao_censura}. '
                f'Você foi silenciado por 20 segundos.'
            )
            await aviso.delete(delay=10)

        except discord.Forbidden:
            print(f"Erro de permissão! Não foi possível moderar o usuário {message.author.name}.")
        except Exception as e:
            print(f"Ocorreu um erro inesperado: {e}")

client.run(TOKEN)
print("Bot foi desligado.")