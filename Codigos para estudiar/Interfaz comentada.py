import os
import pygame

# Escala general y resolución base de referencia para calcular el tamaño de la interfaz
ESCALA = 2.1
ANCHO_BASE = 640
ALTO_BASE = 480

# Dimensiones iniciales de la ventana (se ajustan luego según la pantalla y los recursos)
ANCHO = int(ANCHO_BASE * ESCALA)
ALTO = int(ALTO_BASE * ESCALA)

# Paleta de colores en formato RGB (Rojo, Verde, Azul)
BLANCO = (255, 255, 255)
AZUL = (30, 90, 180)
ROJO = (230, 50, 50)
NEGRO = (20, 20, 20)
VERDE = (40, 150, 80)
NARANJA = (230, 120, 30)
CREMA = (248, 232, 200)
GRIS_PANEL = (35, 25, 25)

# Dimensiones lógicas del tablero de 4 en raya y posición inicial de las casillas
FILAS = 6
COLUMNAS = 7
TAM_CASILLA = int(54 * ESCALA)
INICIO_X = (ANCHO - COLUMNAS * TAM_CASILLA) // 2
INICIO_Y = int(ALTO * 0.16)

# Carpeta donde se encuentra este script (sirve para ubicar imágenes y fuentes locales)
DIRECTORIO_SCRIPT = os.path.dirname(os.path.abspath(__file__))

# Nombres base de los archivos PNG de fichas disponibles para elegir
COLORES_FICHAS = ["ROJO", "VERDE", "AZUL", "MORADO", "NARANJA", "ROSADO"]


def cargar_fuente_pixel(tamano):
    """Carga la fuente pixel local si está disponible; si no, usa respaldo del sistema."""
    archivos_fuente = [
        "04B_30__.TTF",
        "04b30.ttf",
        "04B30.TTF",
    ]
    for archivo in archivos_fuente:
        ruta_local = os.path.join(DIRECTORIO_SCRIPT, archivo)
        if os.path.exists(ruta_local):
            try:
                return pygame.font.Font(ruta_local, tamano)
            except pygame.error:
                # Si el archivo está corrupto o no es compatible, continúa con el siguiente
                pass

    fuentes_pixel = [
        "04b30",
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

    # Último recurso garantizado si no se encontró ninguna fuente anterior
    return pygame.font.SysFont("monospace", tamano, bold=True)


def _cargar_imagen_original(nombre_archivo, convertir_alpha=True):
    """Carga una imagen desde la carpeta del script y optimiza su formato para Pygame."""
    ruta = os.path.join(DIRECTORIO_SCRIPT, nombre_archivo)
    if not os.path.exists(ruta):
        return None
    try:
        img = pygame.image.load(ruta)
        # convert_alpha() conserva canal alfa (transparencia); convert() acelera fondos opacos
        return img.convert_alpha() if convertir_alpha else img.convert()
    except pygame.error:
        return None


def _escalar_por_factor(superficie, factor):
    """Escala una superficie multiplicando ancho y alto por un factor numérico."""
    if superficie is None:
        return None
    w, h = superficie.get_size()
    nuevo_w = max(1, int(w * factor))
    nuevo_h = max(1, int(h * factor))
    return pygame.transform.scale(superficie, (nuevo_w, nuevo_h))


def _recortar_sprite_no_blanco(superficie, region_rect):
    """Recorta una subregión de una hoja de sprites y vuelve transparentes los píxeles casi blancos."""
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


def _crear_fondo_nubes(ancho, alto):
    """Genera un fondo procedural con degradado celeste y nubes con ligera sombra."""
    superficie = pygame.Surface((max(1, ancho), max(1, alto)))
    cielo_arriba = (110, 185, 245)
    cielo_abajo = (195, 232, 255)

    # Dibuja un degradado horizontal línea por línea de arriba hacia abajo
    for y in range(alto):
        t = y / max(1, alto - 1)
        r = int(cielo_arriba[0] + (cielo_abajo[0] - cielo_arriba[0]) * t)
        g = int(cielo_arriba[1] + (cielo_abajo[1] - cielo_arriba[1]) * t)
        b = int(cielo_arriba[2] + (cielo_abajo[2] - cielo_arriba[2]) * t)
        pygame.draw.line(superficie, (r, g, b), (0, y), (ancho, y))

    # Posiciones y radios relativos de cada nube
    nubes = [
        (int(ancho * 0.16), int(alto * 0.22), int(ancho * 0.11)),
        (int(ancho * 0.50), int(alto * 0.15), int(ancho * 0.13)),
        (int(ancho * 0.82), int(alto * 0.26), int(ancho * 0.10)),
        (int(ancho * 0.28), int(alto * 0.68), int(ancho * 0.12)),
        (int(ancho * 0.72), int(alto * 0.72), int(ancho * 0.12)),
    ]

    for cx, cy, radio in nubes:
        radio = max(12, radio)
        sombra_nube = (210, 228, 245)
        color_nube = (250, 252, 255)
        offsets = [
            (-int(radio * 0.65), int(radio * 0.12), int(radio * 0.62)),
            (int(radio * 0.65), int(radio * 0.12), int(radio * 0.62)),
            (0, -int(radio * 0.15), int(radio * 0.78)),
            (0, int(radio * 0.16), int(radio * 0.68)),
        ]
        # Primero se dibuja la sombra desplazada y encima el cuerpo blanco de la nube
        for dx, dy, rad in offsets:
            pygame.draw.circle(superficie, sombra_nube, (cx + dx, cy + dy + 4), max(8, rad))
        for dx, dy, rad in offsets:
            pygame.draw.circle(superficie, color_nube, (cx + dx, cy + dy), max(8, rad))

    return superficie


class ImagenSprite(pygame.sprite.Sprite):
    """Sprite simple para mostrar una superficie en una posición superior izquierda."""

    def __init__(self, superficie, pos=(0, 0)):
        super().__init__()
        self.image = superficie
        self.rect = self.image.get_rect(topleft=pos)


class CampoTextoSprite(pygame.sprite.Sprite):
    """Sprite que renderiza un campo editable con sombra y resalta el campo activo."""

    def __init__(self, texto, fuente, pos_centro, tam_zona):
        super().__init__()
        self.fuente = fuente
        self.pos_centro = pos_centro
        self.tam_zona = tam_zona
        self.image = pygame.Surface(tam_zona, pygame.SRCALPHA)
        self.rect = self.image.get_rect(center=pos_centro)
        self.actualizar_texto(texto, activo=False)

    def actualizar_texto(self, texto, activo=False):
        self.image = pygame.Surface(self.tam_zona, pygame.SRCALPHA)
        color_texto = NARANJA if activo else CREMA
        mostrar = texto if texto != "" else "_"

        sombra = self.fuente.render(mostrar, True, NEGRO)
        render = self.fuente.render(mostrar, True, color_texto)

        # Centra el texto dentro del área del campo
        x = self.tam_zona[0] // 2 - render.get_width() // 2
        y = self.tam_zona[1] // 2 - render.get_height() // 2

        self.image.blit(sombra, (x + max(2, int(ESCALA)), y + max(2, int(ESCALA))))
        self.image.blit(render, (x, y))
        self.rect = self.image.get_rect(center=self.pos_centro)

    def fue_clicado(self, pos_mouse):
        return self.rect.collidepoint(pos_mouse)


class BotonSprite(pygame.sprite.Sprite):
    """Sprite para botones gráficos escalados a una altura objetivo (con rectángulo de respaldo)."""

    def __init__(self, superficie, pos_centro, alto_objetivo):
        super().__init__()
        if superficie is not None:
            w, h = superficie.get_size()
            factor = alto_objetivo / h if h > 0 else 1.0
            self.image = _escalar_por_factor(superficie, factor)
        else:
            self.image = pygame.Surface((int(alto_objetivo * 1.6), alto_objetivo), pygame.SRCALPHA)
            self.image.fill(VERDE)
        self.rect = self.image.get_rect(center=pos_centro)

    def fue_clicado(self, pos_mouse):
        return self.rect.collidepoint(pos_mouse)


class FichaSprite(pygame.sprite.Sprite):
    """Sprite de una ficha colocada en una fila y columna específicas del tablero."""

    def __init__(self, superficie_ficha, fila, col):
        super().__init__()
        self.fila = fila
        self.col = col

        # Deja un pequeño margen interior respecto al tamaño de la casilla
        lado = max(24, TAM_CASILLA - int(10 * ESCALA))
        if superficie_ficha is not None:
            w, h = superficie_ficha.get_size()
            factor = min(lado / w, lado / h)
            self.image = _escalar_por_factor(superficie_ficha, factor)
        else:
            self.image = pygame.Surface((lado, lado), pygame.SRCALPHA)
            pygame.draw.circle(self.image, ROJO, (lado // 2, lado // 2), lado // 2)

        # Calcula el centro en píxeles correspondiente a (fila, col)
        cx = INICIO_X + col * TAM_CASILLA + TAM_CASILLA // 2
        cy = INICIO_Y + fila * TAM_CASILLA + TAM_CASILLA // 2
        self.rect = self.image.get_rect(center=(cx, cy))


def cargar_recursos():
    """Carga fondos, tablero, botones y fichas, y calcula el tamaño y escala de la ventana."""
    global ANCHO, ALTO, TAM_CASILLA, INICIO_X, INICIO_Y

    info_pantalla = pygame.display.Info()
    max_w = int(info_pantalla.current_w * 0.86) if info_pantalla.current_w > 0 else int(ANCHO_BASE * ESCALA)
    max_h = int(info_pantalla.current_h * 0.82) if info_pantalla.current_h > 0 else int(ALTO_BASE * ESCALA)

    ventana1_orig = _cargar_imagen_original("ventana1.png", convertir_alpha=True)
    fondo_orig = _cargar_imagen_original("fondoxd.png", convertir_alpha=False)

    # Ajusta ANCHO y ALTO respetando ESCALA y sin exceder el espacio disponible en pantalla
    base_ref = ventana1_orig if ventana1_orig is not None else fondo_orig
    if base_ref is not None:
        bw, bh = base_ref.get_size()
        escala_real = min(ESCALA, max_w / bw, max_h / bh)
        ANCHO = max(320, int(bw * escala_real))
        ALTO = max(240, int(bh * escala_real))
    else:
        ANCHO = min(max_w, int(ANCHO_BASE * ESCALA))
        ALTO = min(max_h, int(ALTO_BASE * ESCALA))
        escala_real = min(ANCHO / ANCHO_BASE, ALTO / ALTO_BASE)

    fondo_nubes_img = _crear_fondo_nubes(ANCHO, ALTO)

    if ventana1_orig is not None:
        ventana1_img = pygame.transform.scale(ventana1_orig, (ANCHO, ALTO))
    else:
        ventana1_img = fondo_nubes_img.copy()

    if fondo_orig is not None:
        fondo_juego_img = pygame.transform.scale(fondo_orig, (ANCHO, ALTO))
    else:
        fondo_juego_img = fondo_nubes_img.copy()

    # Escala el tablero y recalcula tamaño de casilla y origen (INICIO_X, INICIO_Y)
    tablero_orig = _cargar_imagen_original("tablero.png", convertir_alpha=True)
    if tablero_orig is not None:
        tw, th = tablero_orig.get_size()
        factor_tab = min((ANCHO * 0.65) / tw, (ALTO * 0.65) / th)
        tablero_img = _escalar_por_factor(tablero_orig, factor_tab)
    else:
        lado_celda = int(56 * escala_real)
        tablero_img = pygame.Surface((COLUMNAS * lado_celda, FILAS * lado_celda), pygame.SRCALPHA)
        pygame.draw.rect(tablero_img, AZUL, tablero_img.get_rect(), border_radius=12)

    tab_w, tab_h = tablero_img.get_size()
    TAM_CASILLA = min(tab_w // COLUMNAS, tab_h // FILAS)
    INICIO_X = (ANCHO - COLUMNAS * TAM_CASILLA) // 2
    INICIO_Y = max(int(ALTO * 0.14), (ALTO - FILAS * TAM_CASILLA) // 2 - int(8 * escala_real))

    # Recorta los botones de deshacer y reiniciar desde la hoja botones.png
    hoja_botones = _cargar_imagen_original("botones.png", convertir_alpha=True)
    btn_deshacer_raw = None
    btn_restart_raw = None

    if hoja_botones is not None:
        bw, bh = hoja_botones.get_size()
        rect_deshacer = pygame.Rect(int(bw * 0.31), int(bh * 0.82), int(bw * 0.14), int(bh * 0.17))
        rect_restart = pygame.Rect(int(bw * 0.47), int(bh * 0.82), int(bw * 0.22), int(bh * 0.17))
        btn_deshacer_raw = _recortar_sprite_no_blanco(hoja_botones, rect_deshacer)
        btn_restart_raw = _recortar_sprite_no_blanco(hoja_botones, rect_restart)

    # Carga todas las imágenes de fichas según COLORES_FICHAS
    fichas_imgs = {}
    for color in COLORES_FICHAS:
        fichas_imgs[color] = _cargar_imagen_original(f"{color}.png", convertir_alpha=True)

    return {
        "fondo_nubes": fondo_nubes_img,
        "ventana1": ventana1_img,
        "fondo_juego": fondo_juego_img,
        "tablero": tablero_img,
        "btn_deshacer_raw": btn_deshacer_raw,
        "btn_restart_raw": btn_restart_raw,
        "fichas_imgs": fichas_imgs,
        "escala_real": escala_real,
    }


def inicializar_gui():
    """Inicializa la ventana centrada, las fuentes y los grupos de sprites de la escena."""
    pygame.display.init()
    info = pygame.display.Info()
    temp_w = min(int(info.current_w * 0.86), int(ANCHO_BASE * ESCALA)) if info.current_w > 0 else int(ANCHO_BASE * ESCALA)
    temp_h = min(int(info.current_h * 0.82), int(ALTO_BASE * ESCALA)) if info.current_h > 0 else int(ALTO_BASE * ESCALA)

    pos_x = max(0, (info.current_w - temp_w) // 2) if info.current_w > 0 else 100
    pos_y = max(0, (info.current_h - temp_h) // 2 - 20) if info.current_h > 0 else 60
    os.environ["SDL_VIDEO_WINDOW_POS"] = f"{pos_x},{pos_y}"

    pygame.display.set_mode((temp_w, temp_h))
    recursos = cargar_recursos()

    # Vuelve a centrar la ventana una vez calculados ANCHO y ALTO definitivos
    pos_x = max(0, (info.current_w - ANCHO) // 2) if info.current_w > 0 else pos_x
    pos_y = max(0, (info.current_h - ALTO) // 2 - 20) if info.current_h > 0 else pos_y
    os.environ["SDL_VIDEO_WINDOW_POS"] = f"{pos_x},{pos_y}"

    pantalla = pygame.display.set_mode((ANCHO, ALTO))
    pygame.display.set_caption("Cuatro en raya")

    esc = recursos["escala_real"]
    fuente_titulo = cargar_fuente_pixel(max(22, int(32 * esc)))
    fuente_texto = cargar_fuente_pixel(max(14, int(18 * esc)))
    fuente_pequena = cargar_fuente_pixel(max(11, int(13 * esc)))

    centro_x = ANCHO // 2
    y_botones = min(ALTO - int(40 * esc), INICIO_Y + FILAS * TAM_CASILLA + int(40 * esc))
    alto_boton = max(44, int(58 * esc))

    btn_deshacer = BotonSprite(recursos["btn_deshacer_raw"], (centro_x - int(85 * esc), y_botones), alto_objetivo=alto_boton)
    btn_restart = BotonSprite(recursos["btn_restart_raw"], (centro_x + int(75 * esc), y_botones), alto_objetivo=alto_boton)

    tablero_rect = recursos["tablero"].get_rect(
        center=(INICIO_X + (COLUMNAS * TAM_CASILLA) // 2, INICIO_Y + (FILAS * TAM_CASILLA) // 2)
    )

    escena = {
        "recursos": recursos,
        "fondo": ImagenSprite(recursos["fondo_juego"], (0, 0)),
        "tablero": ImagenSprite(recursos["tablero"], tablero_rect.topleft),
        "fichas": pygame.sprite.Group(),
        "botones": pygame.sprite.Group(btn_deshacer, btn_restart),
        "btn_deshacer": btn_deshacer,
        "btn_restart": btn_restart,
    }
    return pantalla, fuente_titulo, fuente_texto, fuente_pequena, escena


def mostrar_ventana1_titulo(pantalla, recursos, fuente_titulo, fuente_pequena, reloj):
    """Muestra la pantalla inicial hasta que el usuario haga clic o pulse una tecla."""
    esc = recursos["escala_real"]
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

        pantalla.blit(recursos["fondo_nubes"], (0, 0))
        pantalla.blit(recursos["ventana1"], (0, 0))

        titulo = fuente_titulo.render("Cuatro en raya", True, CREMA)
        sombra = fuente_titulo.render("Cuatro en raya", True, NEGRO)
        tx = ANCHO // 2 - titulo.get_width() // 2
        ty = int(ALTO * 0.16)
        pantalla.blit(sombra, (tx + max(2, int(3 * esc)), ty + max(2, int(3 * esc))))
        pantalla.blit(titulo, (tx, ty))

        aviso = fuente_pequena.render("CLIC O TECLA PARA CONTINUAR", True, BLANCO)
        sombra_aviso = fuente_pequena.render("CLIC O TECLA PARA CONTINUAR", True, NEGRO)
        ax = ANCHO // 2 - aviso.get_width() // 2
        ay = int(ALTO * 0.85)
        pantalla.blit(sombra_aviso, (ax + max(2, int(2 * esc)), ay + max(2, int(2 * esc))))
        pantalla.blit(aviso, (ax, ay))

        pygame.display.update()
        reloj.tick(60)


def mostrar_ventana2_configuracion(pantalla, recursos, fuente_texto, fuente_pequena, reloj):
    """Permite editar los nombres de ambos jugadores y elegir colores de ficha sin repetir."""
    esc = recursos["escala_real"]
    nombre1 = "Jugador 1"
    nombre2 = "Jugador 2"
    color1 = "ROJO"
    color2 = "VERDE"
    editando = 1  # 1 = editando Jugador 1, 2 = editando Jugador 2

    sprite_fondo = ImagenSprite(recursos["ventana1"], (0, 0))

    campo1 = CampoTextoSprite(nombre1, fuente_texto, (ANCHO // 2, int(ALTO * 0.28)), (int(ANCHO * 0.45), int(38 * esc)))
    campo2 = CampoTextoSprite(nombre2, fuente_texto, (ANCHO // 2, int(ALTO * 0.39)), (int(ANCHO * 0.45), int(38 * esc)))
    grupo_campos = pygame.sprite.Group(campo1, campo2)

    separacion = int(74 * esc)
    ancho_total = (len(COLORES_FICHAS) - 1) * separacion
    inicio_centro_x = (ANCHO - ancho_total) // 2
    fila_y = int(ALTO * 0.56)
    radio_clic = int(30 * esc)

    zona_iniciar = pygame.Rect(ANCHO // 2 - int(130 * esc), int(ALTO * 0.70), int(260 * esc), int(ALTO * 0.16))

    while True:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                return None

            if evento.type == pygame.MOUSEBUTTONDOWN:
                mouse_pos = evento.pos

                # Clic izquierdo: selecciona campo de texto, asigna color al jugador activo o inicia partida
                if evento.button == 1:
                    if campo1.fue_clicado(mouse_pos):
                        editando = 1
                    elif campo2.fue_clicado(mouse_pos):
                        editando = 2

                    for i in range(len(COLORES_FICHAS)):
                        cx = inicio_centro_x + i * separacion
                        zona_ficha = pygame.Rect(cx - radio_clic, fila_y - radio_clic, radio_clic * 2, radio_clic * 2)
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

                # Clic derecho sobre una ficha: asigna ese color directamente al Jugador 2
                elif evento.button == 3:
                    for i in range(len(COLORES_FICHAS)):
                        cx = inicio_centro_x + i * separacion
                        zona_ficha = pygame.Rect(cx - radio_clic, fila_y - radio_clic, radio_clic * 2, radio_clic * 2)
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
                    # Limita cada nombre a 12 caracteres imprimibles
                    if evento.unicode and evento.unicode.isprintable():
                        if editando == 1 and len(nombre1) < 12:
                            nombre1 = nombre1 + evento.unicode
                        elif editando == 2 and len(nombre2) < 12:
                            nombre2 = nombre2 + evento.unicode

        campo1.actualizar_texto(nombre1, activo=(editando == 1))
        campo2.actualizar_texto(nombre2, activo=(editando == 2))

        pantalla.blit(recursos["fondo_nubes"], (0, 0))
        pantalla.blit(sprite_fondo.image, sprite_fondo.rect)
        grupo_campos.draw(pantalla)

        # Dibuja la fila de fichas; agranda ligeramente las elegidas por J1 y J2
        grupo_fila_fichas = pygame.sprite.Group()
        tam_ficha = int(46 * esc)
        for i in range(len(COLORES_FICHAS)):
            color_actual = COLORES_FICHAS[i]
            cx = inicio_centro_x + i * separacion
            img_ficha = recursos["fichas_imgs"].get(color_actual)

            if img_ficha is not None:
                es_elegido = (color1 == color_actual) or (color2 == color_actual)
                lado = int(tam_ficha * 1.18) if es_elegido else tam_ficha
                superficie_muestra = pygame.transform.scale(img_ficha, (lado, lado))

                sprite_f = ImagenSprite(superficie_muestra, (0, 0))
                sprite_f.rect.center = (cx, fila_y)
                grupo_fila_fichas.add(sprite_f)

        grupo_fila_fichas.draw(pantalla)

        # Dibuja las etiquetas J1 arriba y J2 abajo sobre el color seleccionado
        for i in range(len(COLORES_FICHAS)):
            color_actual = COLORES_FICHAS[i]
            cx = inicio_centro_x + i * separacion
            if color1 == color_actual:
                etq1 = fuente_pequena.render("J1", True, BLANCO)
                somb1 = fuente_pequena.render("J1", True, NEGRO)
                pantalla.blit(somb1, (cx - etq1.get_width() // 2 + 2, fila_y - int(42 * esc) + 2))
                pantalla.blit(etq1, (cx - etq1.get_width() // 2, fila_y - int(42 * esc)))
            if color2 == color_actual:
                etq2 = fuente_pequena.render("J2", True, CREMA)
                somb2 = fuente_pequena.render("J2", True, NEGRO)
                pantalla.blit(somb2, (cx - etq2.get_width() // 2 + 2, fila_y + int(30 * esc) + 2))
                pantalla.blit(etq2, (cx - etq2.get_width() // 2, fila_y + int(30 * esc)))

        pygame.display.update()
        reloj.tick(60)


def sincronizar_fichas_sprite(escena, tablero, color_x, color_o):
    """Mantiene el grupo de sprites de fichas alineado con la matriz del tablero."""
    grupo_fichas = escena["fichas"]
    mapa_actual = {(f.fila, f.col): f for f in grupo_fichas}

    # Elimina sprites de casillas que volvieron a quedar vacías (por ejemplo, al deshacer o reiniciar)
    for (fila, col), sprite_ficha in list(mapa_actual.items()):
        if tablero[fila][col] == ".":
            sprite_ficha.kill()
            del mapa_actual[(fila, col)]

    # Crea sprites para las fichas nuevas que aún no están en el grupo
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
    """Dibuja el fondo, paneles de jugadores, mensaje de estado, tablero, fichas y botones."""
    esc = escena["recursos"]["escala_real"]
    pantalla.fill(NEGRO)
    pantalla.blit(escena["fondo"].image, escena["fondo"].rect)

    # Cajas superiores izquierda y derecha con los nombres de los jugadores
    caja_w = int(175 * esc)
    caja_h = int(48 * esc)
    margen = int(18 * esc)
    caja_izq = pygame.Rect(margen, int(14 * esc), caja_w, caja_h)
    caja_der = pygame.Rect(ANCHO - caja_w - margen, int(14 * esc), caja_w, caja_h)

    pygame.draw.rect(pantalla, GRIS_PANEL, caja_izq, border_radius=max(6, int(8 * esc)))
    pygame.draw.rect(pantalla, CREMA, caja_izq, width=max(2, int(2 * esc)), border_radius=max(6, int(8 * esc)))
    txt_j1 = fuente_pequena.render(nombre_x, True, CREMA)
    pantalla.blit(txt_j1, (caja_izq.centerx - txt_j1.get_width() // 2, caja_izq.centery - txt_j1.get_height() // 2))

    pygame.draw.rect(pantalla, GRIS_PANEL, caja_der, border_radius=max(6, int(8 * esc)))
    pygame.draw.rect(pantalla, CREMA, caja_der, width=max(2, int(2 * esc)), border_radius=max(6, int(8 * esc)))
    txt_j2 = fuente_pequena.render(nombre_o, True, CREMA)
    pantalla.blit(txt_j2, (caja_der.centerx - txt_j2.get_width() // 2, caja_der.centery - txt_j2.get_height() // 2))

    # Determina el mensaje central según haya ganador, empate o turno activo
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
    ey = int(26 * esc)
    pantalla.blit(sombra_estado, (ex + max(2, int(2 * esc)), ey + max(2, int(2 * esc))))
    pantalla.blit(texto_estado, (ex, ey))

    # Dibuja tablero, fichas colocadas y botones inferiores
    pantalla.blit(escena["tablero"].image, escena["tablero"].rect)
    escena["fichas"].draw(pantalla)
    escena["botones"].draw(pantalla)
    
