import os
import pygame

# ==============================================================================
# 1. CONSTANTES DE CONFIGURACIÓN VISUAL Y DEL TABLERO
# ==============================================================================
ANCHO = 680
ALTO = 700

BLANCO = (255, 255, 255)
AZUL = (30, 90, 180)
ROJO = (230, 50, 50)
NEGRO = (20, 20, 20)
VERDE = (40, 150, 80)
NARANJA = (230, 120, 30)
CREMA = (248, 232, 200)
GRIS_PANEL = (35, 25, 25)

FILAS = 6
COLUMNAS = 7
TAM_CASILLA = 80
INICIO_X = 60
INICIO_Y = 130

DIRECTORIO_SCRIPT = os.path.dirname(os.path.abspath(__file__))

COLORES_FICHAS = ["ROJO", "VERDE", "AZUL", "MORADO", "NARANJA", "ROSADO"]


# ==============================================================================
# 2. FUNCIONES AUXILIARES PARA CARGAR FUENTES E IMÁGENES
# ==============================================================================
def cargar_fuente_pixel(tamano):
    """Busca una fuente de estilo pixel en el sistema o usa monoespaciada como respaldo."""
    fuentes_pixel = [
        "Press Start 2P",
        "Silkscreen",
        "VT323",
        "Pixelify Sans",
        "Consolas",
        "Courier New",
        "DejaVu Sans Mono",
    ]
    for nombre in fuentes_pixel:
        ruta = pygame.font.match_font(nombre, bold=True)
        if ruta:
            return pygame.font.Font(ruta, tamano)
    return pygame.font.SysFont("monospace", tamano, bold=True)


def _cargar_imagen(nombre_archivo, tamano=None, convertir_alpha=True):
    """Carga una imagen desde la carpeta del script y la escala si se indica tamano."""
    ruta = os.path.join(DIRECTORIO_SCRIPT, nombre_archivo)
    if not os.path.exists(ruta):
        return None
    try:
        img = pygame.image.load(ruta)
        img = img.convert_alpha() if convertir_alpha else img.convert()
        if tamano is not None:
            img = pygame.transform.scale(img, tamano)
        return img
    except pygame.error:
        return None


def _recortar_sprite_no_blanco(superficie, region_rect):
    """Recorta una región de una hoja de sprites y vuelve transparentes los píxeles casi blancos."""
    if superficie is None:
        return None
    recorte = superficie.subsurface(region_rect).copy()
    ancho, alto = recorte.get_size()
    for y in range(alto):
        for x in range(ancho):
            r, g, b, a = recorte.get_at((x, y))
            if r > 240 and g > 240 and b > 240:
                recorte.set_at((x, y), (r, g, b, 0))
    return recorte


# ==============================================================================
# 3. CLASES DE SPRITES (OBJETOS VISUALES DE PYGAME)
# ==============================================================================
class ImagenSprite(pygame.sprite.Sprite):
    """Sprite genérico para fondos, ventanas y fichas."""
    def __init__(self, superficie, pos=(0, 0)):
        super().__init__()
        self.image = superficie
        self.rect = self.image.get_rect(topleft=pos)


class CampoTextoSprite(pygame.sprite.Sprite):
    """Sprite transparente que dibuja el nombre de un jugador sin añadir cuadros de fondo."""
    def __init__(self, texto, fuente, pos_centro, tam_zona):
        super().__init__()
        self.fuente = fuente
        self.pos_centro = pos_centro
        self.tam_zona = tam_zona
        self.image = pygame.Surface(tam_zona, pygame.SRCALPHA)
        self.rect = self.image.get_rect(center=pos_centro)
        self.actualizar_texto(texto, activo=False)

    def actualizar_texto(self, texto, activo=False):
        """Actualiza el texto mostrado; si está activo, usa color naranja."""
        self.image = pygame.Surface(self.tam_zona, pygame.SRCALPHA)
        color_texto = NARANJA if activo else CREMA
        mostrar = texto if texto != "" else "_"

        sombra = self.fuente.render(mostrar, True, NEGRO)
        render = self.fuente.render(mostrar, True, color_texto)

        x = self.tam_zona[0] // 2 - render.get_width() // 2
        y = self.tam_zona[1] // 2 - render.get_height() // 2

        self.image.blit(sombra, (x + 2, y + 2))
        self.image.blit(render, (x, y))
        self.rect = self.image.get_rect(center=self.pos_centro)

    def fue_clicado(self, pos_mouse):
        return self.rect.collidepoint(pos_mouse)


class BotonSprite(pygame.sprite.Sprite):
    """Sprite para los botones de Deshacer movimiento y Nueva partida (Restart)."""
    def __init__(self, superficie, pos_centro, tam_destino):
        super().__init__()
        if superficie is not None:
            self.image = pygame.transform.scale(superficie, tam_destino)
        else:
            self.image = pygame.Surface(tam_destino, pygame.SRCALPHA)
            self.image.fill(VERDE)
        self.rect = self.image.get_rect(center=pos_centro)

    def fue_clicado(self, pos_mouse):
        return self.rect.collidepoint(pos_mouse)


class FichaSprite(pygame.sprite.Sprite):
    """Sprite de una ficha colocada en la casilla (fila, col) del tablero."""
    def __init__(self, superficie_ficha, fila, col):
        super().__init__()
        self.fila = fila
        self.col = col

        lado = TAM_CASILLA - 14
        if superficie_ficha is not None:
            self.image = pygame.transform.scale(superficie_ficha, (lado, lado))
        else:
            self.image = pygame.Surface((lado, lado), pygame.SRCALPHA)
            pygame.draw.circle(self.image, ROJO, (lado // 2, lado // 2), lado // 2)

        cx = INICIO_X + col * TAM_CASILLA + TAM_CASILLA // 2
        cy = INICIO_Y + fila * TAM_CASILLA + TAM_CASILLA // 2
        self.rect = self.image.get_rect(center=(cx, cy))


# ==============================================================================
# 4. CARGA DE RECURSOS E INICIALIZACIÓN DE LA ESCENA
# ==============================================================================
def cargar_recursos():
    """Carga ventanas, fondo, tablero, botones y fichas en un diccionario."""
    ventana1_img = _cargar_imagen("ventana1.png", (ANCHO, ALTO), convertir_alpha=False)
    if ventana1_img is None:
        ventana1_img = _cargar_imagen("fondoxd.png", (ANCHO, ALTO), convertir_alpha=False)
    if ventana1_img is None:
        ventana1_img = pygame.Surface((ANCHO, ALTO))
        ventana1_img.fill((70, 150, 230))

    fondo_juego_img = _cargar_imagen("fondoxd.png", (ANCHO, ALTO), convertir_alpha=False)
    if fondo_juego_img is None:
        fondo_juego_img = ventana1_img.copy()

    tablero_img = _cargar_imagen("tablero.png", (COLUMNAS * TAM_CASILLA, FILAS * TAM_CASILLA), convertir_alpha=True)
    if tablero_img is None:
        tablero_img = pygame.Surface((COLUMNAS * TAM_CASILLA, FILAS * TAM_CASILLA), pygame.SRCALPHA)
        pygame.draw.rect(tablero_img, AZUL, tablero_img.get_rect(), border_radius=8)

    hoja_botones = _cargar_imagen("botones.png", None, convertir_alpha=True)
    btn_deshacer_raw = None
    btn_restart_raw = None

    if hoja_botones is not None:
        bw, bh = hoja_botones.get_size()
        rect_deshacer = pygame.Rect(int(bw * 0.31), int(bh * 0.82), int(bw * 0.14), int(bh * 0.17))
        rect_restart = pygame.Rect(int(bw * 0.47), int(bh * 0.82), int(bw * 0.22), int(bh * 0.17))
        btn_deshacer_raw = _recortar_sprite_no_blanco(hoja_botones, rect_deshacer)
        btn_restart_raw = _recortar_sprite_no_blanco(hoja_botones, rect_restart)

    fichas_imgs = {}
    for color in COLORES_FICHAS:
        fichas_imgs[color] = _cargar_imagen(f"{color}.png", (TAM_CASILLA - 14, TAM_CASILLA - 14), convertir_alpha=True)

    return {
        "ventana1": ventana1_img,
        "fondo_juego": fondo_juego_img,
        "tablero": tablero_img,
        "btn_deshacer_raw": btn_deshacer_raw,
        "btn_restart_raw": btn_restart_raw,
        "fichas_imgs": fichas_imgs,
    }


def inicializar_gui():
    """Inicializa la ventana, fuentes pixel y sprites principales del juego."""
    pantalla = pygame.display.set_mode((ANCHO, ALTO))
    pygame.display.set_caption("Cuatro en raya")

    fuente_titulo = cargar_fuente_pixel(30)
    fuente_texto = cargar_fuente_pixel(16)
    fuente_pequena = cargar_fuente_pixel(12)

    recursos = cargar_recursos()

    btn_deshacer = BotonSprite(recursos["btn_deshacer_raw"], (235, 645), (90, 76))
    btn_restart = BotonSprite(recursos["btn_restart_raw"], (415, 645), (150, 76))

    escena = {
        "recursos": recursos,
        "fondo": ImagenSprite(recursos["fondo_juego"], (0, 0)),
        "tablero": ImagenSprite(recursos["tablero"], (INICIO_X, INICIO_Y)),
        "fichas": pygame.sprite.Group(),
        "botones": pygame.sprite.Group(btn_deshacer, btn_restart),
        "btn_deshacer": btn_deshacer,
        "btn_restart": btn_restart,
    }
    return pantalla, fuente_titulo, fuente_texto, fuente_pequena, escena


# ==============================================================================
# 5. PANTALLA 1: TÍTULO ("Cuatro en raya" sobre ventana1.png)
# ==============================================================================
def mostrar_ventana1_titulo(pantalla, recursos, fuente_titulo, fuente_pequena, reloj):
    """Muestra ventana1.png y el título en fuente pixel hasta que el usuario avance."""
    while True:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                return False
            if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                return True
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_ESCAPE:
                    return False
                return True

        pantalla.blit(recursos["ventana1"], (0, 0))

        titulo = fuente_titulo.render("Cuatro en raya", True, CREMA)
        sombra = fuente_titulo.render("Cuatro en raya", True, NEGRO)
        tx = ANCHO // 2 - titulo.get_width() // 2
        ty = 110
        pantalla.blit(sombra, (tx + 3, ty + 3))
        pantalla.blit(titulo, (tx, ty))

        aviso = fuente_pequena.render("CLIC O TECLA PARA CONTINUAR", True, BLANCO)
        sombra_aviso = fuente_pequena.render("CLIC O TECLA PARA CONTINUAR", True, NEGRO)
        ax = ANCHO // 2 - aviso.get_width() // 2
        ay = ALTO - 70
        pantalla.blit(sombra_aviso, (ax + 2, ay + 2))
        pantalla.blit(aviso, (ax, ay))

        pygame.display.update()
        reloj.tick(60)


# ==============================================================================
# 6. PANTALLA 2: NOMBRES Y UNA SOLA FILA DE FICHAS SOBRE ventana1.png
# ==============================================================================
def mostrar_ventana2_configuracion(pantalla, recursos, fuente_texto, fuente_pequena, reloj):
    """
    Usa ventana1.png como fondo, sprites para los nombres de ambos jugadores
    (sin cuadros dibujados encima) y una sola fila de fichas para elegir color:
    - Clic izquierdo: asigna color a Jugador 1.
    - Clic derecho: asigna color a Jugador 2.
    - TAB o clic en el nombre: cambia qué jugador está escribiendo su nombre.
    """
    nombre1 = "Jugador 1"
    nombre2 = "Jugador 2"
    color1 = "ROJO"
    color2 = "VERDE"
    editando = 1  # 1 = Jugador 1, 2 = Jugador 2

    sprite_fondo = ImagenSprite(recursos["ventana1"], (0, 0))

    # Sprites de texto para los nombres (sin cajas rectangulares superpuestas)
    campo1 = CampoTextoSprite(nombre1, fuente_texto, (ANCHO // 2, 235), (380, 38))
    campo2 = CampoTextoSprite(nombre2, fuente_texto, (ANCHO // 2, 310), (380, 38))
    grupo_campos = pygame.sprite.Group(campo1, campo2)

    # Coordenadas de la única fila de fichas centrada horizontalmente
    tam_base = 44
    separacion = 76
    ancho_total = (len(COLORES_FICHAS) - 1) * separacion
    inicio_centro_x = (ANCHO - ancho_total) // 2
    fila_y = 415

    # Zona inferior para iniciar la partida con clic
    zona_iniciar = pygame.Rect(210, 520, 260, 80)

    while True:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                return None

            if evento.type == pygame.MOUSEBUTTONDOWN:
                mouse_pos = evento.pos

                # Clic izquierdo: seleccionar nombre a editar, ficha de J1 o iniciar
                if evento.button == 1:
                    if campo1.fue_clicado(mouse_pos):
                        editando = 1
                    elif campo2.fue_clicado(mouse_pos):
                        editando = 2

                    for i in range(len(COLORES_FICHAS)):
                        cx = inicio_centro_x + i * separacion
                        zona_ficha = pygame.Rect(cx - 28, fila_y - 28, 56, 56)
                        if zona_ficha.collidepoint(mouse_pos):
                            elegido = COLORES_FICHAS[i]
                            if editando == 1:
                                if elegido == color2:
                                    color2 = color1
                                color1 = elegido
                            else:
                                if elegido == color1:
                                    color1 = color2
                                color2 = elegido

                    if zona_iniciar.collidepoint(mouse_pos):
                        if nombre1.strip() == "":
                            nombre1 = "Jugador 1"
                        if nombre2.strip() == "":
                            nombre2 = "Jugador 2"
                        return nombre1.strip(), nombre2.strip(), color1, color2

                # Clic derecho: asigna directamente el color al Jugador 2
                elif evento.button == 3:
                    for i in range(len(COLORES_FICHAS)):
                        cx = inicio_centro_x + i * separacion
                        zona_ficha = pygame.Rect(cx - 28, fila_y - 28, 56, 56)
                        if zona_ficha.collidepoint(mouse_pos):
                            elegido = COLORES_FICHAS[i]
                            if elegido == color1:
                                color1 = color2
                            color2 = elegido

            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_ESCAPE:
                    return None
                elif evento.key == pygame.K_TAB:
                    editando = 2 if editando == 1 else 1
                elif evento.key == pygame.K_RETURN:
                    if nombre1.strip() == "":
                        nombre1 = "Jugador 1"
                    if nombre2.strip() == "":
                        nombre2 = "Jugador 2"
                    return nombre1.strip(), nombre2.strip(), color1, color2
                elif evento.key == pygame.K_BACKSPACE:
                    if editando == 1:
                        nombre1 = nombre1[:-1]
                    else:
                        nombre2 = nombre2[:-1]
                else:
                    if evento.unicode and evento.unicode.isprintable():
                        if editando == 1 and len(nombre1) < 12:
                            nombre1 = nombre1 + evento.unicode
                        elif editando == 2 and len(nombre2) < 12:
                            nombre2 = nombre2 + evento.unicode

        campo1.actualizar_texto(nombre1, activo=(editando == 1))
        campo2.actualizar_texto(nombre2, activo=(editando == 2))

        pantalla.blit(sprite_fondo.image, sprite_fondo.rect)
        grupo_campos.draw(pantalla)

        # Una sola fila de fichas usando sprites
        grupo_fila_fichas = pygame.sprite.Group()
        for i in range(len(COLORES_FICHAS)):
            color_actual = COLORES_FICHAS[i]
            cx = inicio_centro_x + i * separacion
            img_ficha = recursos["fichas_imgs"].get(color_actual)

            if img_ficha is not None:
                # Si algún jugador eligió este color, se agranda un poco para destacarlo
                es_elegido = (color1 == color_actual) or (color2 == color_actual)
                tam = 54 if es_elegido else tam_base
                sprite_f = ImagenSprite(pygame.transform.scale(img_ficha, (tam, tam)), (0, 0))
                sprite_f.rect.center = (cx, fila_y)
                grupo_fila_fichas.add(sprite_f)

        grupo_fila_fichas.draw(pantalla)

        # Etiquetas pequeñas sobre/bajo las fichas elegidas para distinguir J1 y J2
        for i in range(len(COLORES_FICHAS)):
            color_actual = COLORES_FICHAS[i]
            cx = inicio_centro_x + i * separacion
            if color1 == color_actual:
                etq1 = fuente_pequena.render("J1", True, BLANCO)
                somb1 = fuente_pequena.render("J1", True, NEGRO)
                pantalla.blit(somb1, (cx - etq1.get_width() // 2 + 1, fila_y - 46 + 1))
                pantalla.blit(etq1, (cx - etq1.get_width() // 2, fila_y - 46))
            if color2 == color_actual:
                etq2 = fuente_pequena.render("J2", True, CREMA)
                somb2 = fuente_pequena.render("J2", True, NEGRO)
                pantalla.blit(somb2, (cx - etq2.get_width() // 2 + 1, fila_y + 32 + 1))
                pantalla.blit(etq2, (cx - etq2.get_width() // 2, fila_y + 32))

        pygame.display.update()
        reloj.tick(60)


# ==============================================================================
# 7. PANTALLA 3: TABLERO DE JUEGO Y SINCRONIZACIÓN DE FICHAS
# ==============================================================================
def sincronizar_fichas_sprite(escena, tablero, color_x, color_o):
    """Sincroniza los FichaSprite del tablero con la matriz lógica 6x7."""
    grupo_fichas = escena["fichas"]
    mapa_actual = {(f.fila, f.col): f for f in grupo_fichas}

    for (fila, col), sprite_ficha in list(mapa_actual.items()):
        if tablero[fila][col] == ".":
            sprite_ficha.kill()
            del mapa_actual[(fila, col)]

    fichas_imgs = escena["recursos"]["fichas_imgs"]
    for fila in range(FILAS):
        for col in range(COLUMNAS):
            celda = tablero[fila][col]
            if celda != "." and (fila, col) not in mapa_actual:
                color_clave = color_x if celda == "X" else color_o
                superficie_ficha = fichas_imgs.get(color_clave)
                nueva_ficha = FichaSprite(superficie_ficha, fila, col)
                grupo_fichas.add(nueva_ficha)


def dibujar_tablero(
    pantalla,
    fuente_texto,
    fuente_pequena,
    tablero,
    jugador,
    ganador,
    empate,
    nombre_x,
    nombre_o,
    escena,
    color_x="ROJO",
    color_o="VERDE",
):
    """Dibuja fondo, nombres, estado de partida, tablero, fichas y botones."""
    pantalla.blit(escena["fondo"].image, escena["fondo"].rect)

    caja_izq = pygame.Rect(20, 22, 175, 68)
    caja_der = pygame.Rect(ANCHO - 195, 22, 175, 68)

    pygame.draw.rect(pantalla, GRIS_PANEL, caja_izq, border_radius=6)
    pygame.draw.rect(pantalla, CREMA, caja_izq, width=2, border_radius=6)
    txt_j1 = fuente_pequena.render(nombre_x, True, CREMA)
    pantalla.blit(txt_j1, (caja_izq.centerx - txt_j1.get_width() // 2, caja_izq.centery - txt_j1.get_height() // 2))

    pygame.draw.rect(pantalla, GRIS_PANEL, caja_der, border_radius=6)
    pygame.draw.rect(pantalla, CREMA, caja_der, width=2, border_radius=6)
    txt_j2 = fuente_pequena.render(nombre_o, True, CREMA)
    pantalla.blit(txt_j2, (caja_der.centerx - txt_j2.get_width() // 2, caja_der.centery - txt_j2.get_height() // 2))

    if ganador == "X":
        mensaje = f"GANA {nombre_x.upper()}!"
    elif ganador == "O":
        mensaje = f"GANA {nombre_o.upper()}!"
    elif empate:
        mensaje = "EMPATE!"
    elif jugador == "X":
        mensaje = f"TURNO: {nombre_x.upper()}"
    else:
        mensaje = f"TURNO: {nombre_o.upper()}"

    texto_estado = fuente_texto.render(mensaje, True, BLANCO)
    sombra_estado = fuente_texto.render(mensaje, True, NEGRO)
    ex = ANCHO // 2 - texto_estado.get_width() // 2
    ey = 45
    pantalla.blit(sombra_estado, (ex + 2, ey + 2))
    pantalla.blit(texto_estado, (ex, ey))

    pantalla.blit(escena["tablero"].image, escena["tablero"].rect)
    escena["fichas"].draw(pantalla)
    escena["botones"].draw(pantalla)