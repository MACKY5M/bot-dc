import discord
from discord.ext import commands
from discord import app_commands
import io

# ==========================================
# ⚙️ CONFIGURACIÓN DE LA ROSA DIAMANTADA ⚙️
# ==========================================
TOKEN = "MTU4MDc0NTkyMDg5MzY4NTg4MQ.GXyIuc.A_J_9_OF5tAUgJAYawMulUkU82p_j6fBvYGOAw"

# IDs configurados para tu servidor
ID_CANAL_BIENVENIDAS = 1580731274006372473   # Canal donde llega la foto de bienvenida
ID_CANAL_LOGS_TICKETS = 1580739369512468510  # Canal ・📜 ʟᴏɢꜱ-ᴛɪᴄᴋᴇᴛꜱ
ID_CATEGORIA_TICKETS = 1580739369512468510   # Categoría donde se abrirán los tickets (revisa si es el ID de la categoría o del canal)
ID_ROL_VERIFICADO = 1580746973190037657      # Rol que se da al verificarse
ID_ROL_JEFATURA = 1580731250048499782        # Rol ・👑 ᴊᴇꜰᴀᴛᴜʀᴀ (verá los tickets)

COLOR_ROSA = 0xFF1493  # Rosa intenso diamantado

# ==========================================
# 🛡️ BOTONES PERSISTENTES (NO SE ROMPEN AL REINICIAR)
# ==========================================
class BotonVerificacion(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="✅ Verificarse en LARD", style=discord.ButtonStyle.success, custom_id="lard_verificar")
    async def verificar(self, interaction: discord.Interaction, button: discord.ui.Button):
        rol = interaction.guild.get_role(ID_ROL_VERIFICADO)
        if rol in interaction.user.roles:
            await interaction.response.send_message("💎 Ya estás verificado en **La Rosa Diamantada**.", ephemeral=True)
        else:
            await interaction.user.add_roles(rol)
            await interaction.response.send_message("💎 ¡Verificación completada! Bienvenido/a a **La Rosa Diamantada**.", ephemeral=True)


class BotonAbrirTicket(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="🎫 Abrir Ticket / Postular", style=discord.ButtonStyle.danger, custom_id="lard_abrir_ticket")
    async def abrir_ticket(self, interaction: discord.Interaction, button: discord.ui.Button):
        guild = interaction.guild
        categoria = guild.get_channel(1580750032758513714)
        rol_jefatura = guild.get_role(1580731258202366053)

        # Verificar si ya tiene un ticket abierto
        nombre_canal = f"ticket-{interaction.user.name.lower()}"
        existente = discord.utils.get(guild.text_channels, name=nombre_canal)
        if existente:
            await interaction.response.send_message(f"❌ Ya tienes un ticket abierto en {existente.mention}.", ephemeral=True)
            return

        # Permisos del ticket privado
        overwrites = {
            guild.default_role: discord.PermissionOverwrite(read_messages=False),
            interaction.user: discord.PermissionOverwrite(read_messages=True, send_messages=True, attach_files=True),
            rol_jefatura: discord.PermissionOverwrite(read_messages=True, send_messages=True, manage_channels=True)
        }

        canal = await guild.create_text_channel(name=nombre_canal, category=categoria, overwrites=overwrites)
        
        embed = discord.Embed(
            title="💎 𝐒𝐎𝐏𝐎𝐑𝐓𝐄 𝐘 𝐏𝐎𝐒𝐓𝐔𝐋𝐀𝐂𝐈𝐎𝐍𝐄𝐒 — 𝐋𝐀 𝐑𝐎𝐒𝐀 𝐃𝐈𝐀𝐌𝐀𝐍𝐓𝐀𝐃𝐀",
            description=f"Hola {interaction.user.mention}, un miembro de {rol_jefatura.mention} te atenderá en breve.\n\nExplica el motivo de tu ticket o deja tu formulario de postulación aquí abajo.",
            color=COLOR_ROSA
        )
        await canal.send(content=f"{interaction.user.mention} | {rol_jefatura.mention}", embed=embed, view=BotonCerrarTicket())
        await interaction.response.send_message(f"🎫 Tu ticket ha sido creado: {canal.mention}", ephemeral=True)


class BotonCerrarTicket(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="🔒 Cerrar Ticket", style=discord.ButtonStyle.secondary, custom_id="lard_cerrar_ticket")
    async def cerrar_ticket(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_message("📜 Guardando transcripción en `logs-tickets` y cerrando en 5 segundos...")
        
        # Crear registro de mensajes del ticket
        mensajes = []
        async for msg in interaction.channel.history(limit=200, oldest_first=True):
            mensajes.append(f"[{msg.created_at.strftime('%Y-%m-%d %H:%M')}] {msg.author}: {msg.content}")
        
        historial = "\n".join(mensajes) if mensajes else "Sin mensajes."
        archivo_log = discord.File(io.BytesIO(historial.encode("utf-8")), filename=f"log-{interaction.channel.name}.txt")

        canal_logs = interaction.guild.get_channel(1580740050218393680)
        if canal_logs:
            embed_log = discord.Embed(
                title="📜 Ticket Cerrado",
                description=f"**Canal:** `{interaction.channel.name}`\n**Cerrado por:** {interaction.user.mention}",
                color=COLOR_ROSA
            )
            await canal_logs.send(embed=embed_log, file=archivo_log)

        await discord.utils.sleep_until(discord.utils.utcnow() + discord.timedelta(seconds=5))
        await interaction.channel.delete()


# ==========================================
# 🤖 INICIALIZACIÓN DEL BOT
# ==========================================
class BotLARD(commands.Bot):
    def __init__(self):
        intents = discord.Intents.all()
        super().__init__(command_prefix="!", intents=intents)

    async def setup_hook(self):
        self.add_view(BotonVerificacion())
        self.add_view(BotonAbrirTicket())
        self.add_view(BotonCerrarTicket())
        await self.tree.sync()

bot = BotLARD()

@bot.event
async def on_ready():
    print(f"💎 Bot conectado como {bot.user} | LA ROSA DIAMANTADA activa.")

# ==========================================
# 👋 EVENTO DE BIENVENIDA CON TU IMAGEN
# ==========================================
@bot.event
async def on_member_join(member: discord.Member):
    canal = member.guild.get_channel(ID_CANAL_BIENVENIDAS)
    if canal:
        embed = discord.Embed(
            title="𝐋𝐀 𝐑𝐎𝐒𝐀 𝐃𝐈𝐀𝐌𝐀𝐍𝐓𝐀𝐃𝐀",
            description=f"Bienvenido/a {member.mention} .\n\n・✅ verificate para acceder al servidor.\n・👑.",
            color=COLOR_ROSA
        )
        embed.set_image(url="attachment://bienvenida.jpg")
        embed.set_footer(text=f"Miembro #{member.guild.member_count} • La Rosa Diamantada")

        archivo = discord.File("bienvenida.jpg", filename="bienvenida.jpg")
        await canal.send(content=f"¡Nuevo ingreso! {member.mention}", embed=embed, file=archivo)

# ==========================================
# ⚡ COMANDOS SLASH (/) PARA JEFATURA
# ==========================================
@bot.tree.command(name="panel_verificacion", description="Envía el panel con botón de verificación")
@app_commands.checks.has_permissions(administrator=True)
async def panel_verificacion(interaction: discord.Interaction):
    embed = discord.Embed(
        title="🛡️ 𝐕𝐄𝐑𝐈𝐅𝐈𝐂𝐀𝐂𝐈𝐎́𝐍 — 𝐋𝐀 𝐑𝐎𝐒𝐀 𝐃𝐈𝐀𝐌𝐀𝐍𝐓𝐀𝐃𝐀",
        description="Pulsa el botón verde de abajo para verificarte, aceptar las normas y obtener acceso completo al servidor.",
        color=COLOR_ROSA
    )
    await interaction.channel.send(embed=embed, view=BotonVerificacion())
    await interaction.response.send_message("✅ Panel enviado.", ephemeral=True)

@bot.tree.command(name="panel_tickets", description="Envía el panel para abrir tickets o postular")
@app_commands.checks.has_permissions(administrator=True)
async def panel_tickets(interaction: discord.Interaction):
    embed = discord.Embed(
        title="🎫 𝐓𝐈𝐂𝐊𝐄𝐓𝐒 𝐘 𝐏𝐎𝐒𝐓𝐔𝐋𝐀𝐂𝐈𝐎𝐍𝐄𝐒 — 𝐋𝐀 𝐑𝐎𝐒𝐀 𝐃𝐈𝐀𝐌𝐀𝐍𝐓𝐀𝐃𝐀",
        description="¿Quieres unirte a la orga o contactar con Jefatura?\n\nPulsa el botón de abajo para abrir un canal privado.",
        color=COLOR_ROSA
    )
    await interaction.channel.send(embed=embed, view=BotonAbrirTicket())
    await interaction.response.send_message("✅ Panel de tickets enviado.", ephemeral=True)

@bot.tree.command(name="anuncio", description="Publica un comunicado oficial de La Rosa Diamantada")
@app_commands.checks.has_permissions(administrator=True)
async def anuncio(interaction: discord.Interaction, titulo: str, mensaje: str):
    embed = discord.Embed(
        title=f"💎 {titulo.upper()}",
        description=mensaje,
        color=COLOR_ROSA
    )
    embed.set_footer(text="Comunicado Oficial • La Rosa Diamantada")
    await interaction.channel.send(content="@everyone", embed=embed)
    await interaction.response.send_message("✅ Anuncio publicado.", ephemeral=True)

bot.run(TOKEN)