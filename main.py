
import os
import discord
import wavelink
from discord import app_commands
from discord.ext import commands

TOKEN = os.getenv("DISCORD_TOKEN")

LAVALINK_HOST = os.getenv("LAVALINK_HOST", "lavalink.cloudewave.in")
LAVALINK_PORT = int(os.getenv("LAVALINK_PORT", "2336"))
LAVALINK_PASSWORD = os.getenv("LAVALINK_PASSWORD", "cloudewave.in")
LAVALINK_SSL = os.getenv("LAVALINK_SSL", "false").lower() == "true"

intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)


@bot.event
async def on_ready():
    print(f"DZ7 MUSIC conectado como {bot.user}")

    try:
        synced = await bot.tree.sync()
        print(f"{len(synced)} comandos sincronizados.")
    except Exception as error:
        print(f"Erro ao sincronizar comandos: {error}")


@bot.event
async def setup_hook():
    node = wavelink.Node(
        uri=f"{'https' if LAVALINK_SSL else 'http'}://{LAVALINK_HOST}:{LAVALINK_PORT}",
        password=LAVALINK_PASSWORD,
    )

    try:
        await wavelink.Pool.connect(nodes=[node], client=bot)
        print("Conexão com Lavalink solicitada.")
    except Exception as error:
        print(f"Falha ao conectar ao Lavalink: {error}")


@bot.tree.command(name="play", description="Tocar uma música ou pesquisa")
@app_commands.describe(busca="Nome da música ou link")
async def play(interaction: discord.Interaction, busca: str):
    await interaction.response.defer()

    if not interaction.user.voice or not interaction.user.voice.channel:
        return await interaction.followup.send(
            "Entre em um canal de voz primeiro."
        )

    try:
        player = interaction.guild.voice_client

        if not player:
            player = await interaction.user.voice.channel.connect(
                cls=wavelink.Player
            )

        tracks = await wavelink.Playable.search(busca)

        if not tracks:
            return await interaction.followup.send(
                "Não encontrei essa música."
            )

        track = tracks[0]
        await player.play(track)

        await interaction.followup.send(
            f"🎵 Tocando agora: **{track.title}**"
        )

    except Exception as error:
        await interaction.followup.send(
            f"Não consegui tocar essa música: {error}"
        )


@bot.tree.command(name="stop", description="Parar a música e sair do canal")
async def stop(interaction: discord.Interaction):
    player = interaction.guild.voice_client

    if not player:
        return await interaction.response.send_message(
            "Não estou em um canal de voz."
        )

    await player.disconnect()
    await interaction.response.send_message("⏹️ Música parada.")


@bot.tree.command(name="pause", description="Pausar a música")
async def pause(interaction: discord.Interaction):
    player = interaction.guild.voice_client

    if not player:
        return await interaction.response.send_message(
            "Não estou tocando em um canal."
        )

    await player.pause(True)
    await interaction.response.send_message("⏸️ Música pausada.")


@bot.tree.command(name="resume", description="Continuar a música")
async def resume(interaction: discord.Interaction):
    player = interaction.guild.voice_client

    if not player:
        return await interaction.response.send_message(
            "Não estou tocando em um canal."
        )

    await player.pause(False)
    await interaction.response.send_message("▶️ Música retomada.")


@bot.tree.command(name="skip", description="Pular a música atual")
async def skip(interaction: discord.Interaction):
    player = interaction.guild.voice_client

    if not player:
        return await interaction.response.send_message(
            "Não estou tocando em um canal."
        )

    await player.stop()
    await interaction.response.send_message("⏭️ Música pulada.")


@bot.tree.command(name="queue", description="Ver a fila de músicas")
async def queue(interaction: discord.Interaction):
    player = interaction.guild.voice_client

    if not player or not player.current:
        return await interaction.response.send_message(
            "Não há música tocando agora."
        )

    await interaction.response.send_message(
        f"🎶 Tocando: **{player.current.title}**"
    )


if not TOKEN:
    raise RuntimeError("Configure a variável DISCORD_TOKEN na hospedagem.")

bot.run(TOKEN)
