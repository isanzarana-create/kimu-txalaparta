#!/usr/bin/env python3
"""Genera la web estática de Kimu Txalaparta (ES + EU) en public/.

Uso:  python3 tools/build.py
Todo el contenido está en el diccionario T (una entrada por idioma).
Lo marcado con tbd("...") se ve en la web con borde discontinuo: es contenido pendiente.
"""
import json, html, os, pathlib, datetime, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
PUB = ROOT / "public"
BASE = "https://kimutxalaparta.org"
TODAY = datetime.date.today().isoformat()
CHANGED_PATHS = set()  # rutas cuyo contenido generado difiere del ya publicado (para lastmod real)

EMAIL = "ignacio@musubigara.org"
WA_NUM = "34620463558"
IG = "https://www.instagram.com/kimutxalaparta/"
YT = "https://www.youtube.com/@kimutxalaparta"
FB = "https://www.facebook.com/kimutxalaparta/"
SPOTIFY = "https://open.spotify.com/search/Kimu%20Txalaparta"  # PENDIENTE: enlace al perfil de artista
SHOW_NAME = "Kimu Berriak"  # nombre del espectáculo de la oferta "Concierto" (no se traduce)
MUSUBI = "https://musubigara.org"
MUSUBI_LINK = f'<a href="{MUSUBI}" target="_blank" rel="noopener">Musubigara®</a>'

def e(s):
    return html.escape(s, quote=True)

def tbd(s):
    return f'<em class="tbd" title="Pendiente de confirmar">{s}</em>'

ICON = {
 "ig": '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="2.5" y="2.5" width="19" height="19" rx="5"/><circle cx="12" cy="12" r="4"/><line x1="17.5" y1="6.5" x2="17.51" y2="6.5"/></svg>',
 "yt": '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"><rect x="2" y="5" width="20" height="14" rx="4"/><path d="M10 9.2v5.6l4.8-2.8z" fill="currentColor"/></svg>',
 "sp": '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><circle cx="12" cy="12" r="9.5"/><path d="M7 9.3c3.4-1 7.2-.7 10 .9"/><path d="M7.6 12.4c2.8-.8 5.8-.5 8.2.8"/><path d="M8.2 15.3c2.2-.6 4.4-.4 6.3.6"/></svg>',
 "fb": '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M14.5 21v-7.5h2.6l.4-3h-3v-1.9c0-.9.3-1.5 1.5-1.5h1.6V4.4a21 21 0 0 0-2.3-.1c-2.3 0-3.8 1.4-3.8 3.9v2.3H9v3h2.5V21"/></svg>',
 "wa": '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M20.5 11.7a8.5 8.5 0 0 1-12.6 7.5L3.5 20.5l1.4-4.3A8.5 8.5 0 1 1 20.5 11.7z"/><path d="M9.4 8.5c.2 0 .4.1.5.3l.7 1.5c.1.2 0 .4-.1.5l-.5.5c-.1.1-.1.2-.1.3.3.9 1.5 2.1 2.4 2.4.1 0 .2 0 .3-.1l.5-.5c.1-.1.3-.2.5-.1l1.5.7c.2.1.3.3.3.5 0 1-.8 1.7-1.7 1.7-2.9 0-5.9-3-5.9-5.9 0-.9.7-1.7 1.6-1.8z"/></svg>',
 "arrow": '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14"/><path d="M13 6l6 6-6 6"/></svg>',
 "dl": '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 4v11"/><path d="M7 10l5 5 5-5"/><path d="M5 20h14"/></svg>',
 "wave": '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><circle cx="12" cy="12" r="2.2"/><path d="M12 4.2v3.4"/><path d="M12 16.4v3.4"/><path d="M4.2 12h3.4"/><path d="M16.4 12h3.4"/><path d="M6.8 6.8l2.4 2.4"/><path d="M14.8 14.8l2.4 2.4"/><path d="M17.2 6.8l-2.4 2.4"/><path d="M9.2 14.8l-2.4 2.4"/></svg>',
}

VIDEOS = [  # id, título, miniatura grande
 ("d8M4dUgAjjE", "Arditurriko meategian (Oiartzun) · bakarka", True),
 ("A3yv-FnBFF0", "«Zahar Berri» · zuzenean", False),
 ("NPlcK7zX5NM", "«Intro & Agurra» · zuzenean", False),
 ("8ttP5DT_TsE", "«Sambao» · bideoklipa", False),
 ("X9DWKymqqak", "«Agurra» · harrizko txalaparta", False),
 ("54pJoDG15Io", "Otsozelaiako lezetan (Isturitze)", False),
 ("wCQIxSptv14", "«Tetris / Korobeiniki»", False),
 ("bU86T62306g", "«Primavera» (L. Einaudi) · arpa eta txalaparta", False),
]
# Fotos reales de Sergio y Nagore en directo (sustituyen a 4 de las 6 capturas de vídeo de antes)
PHOTOS = ["kimu-sergio-nagore-01", "kimu-sergio-nagore-02", "kimu-sergio-nagore-03", "kimu-sergio-nagore-04", "v-A3yv-FnBFF0", "v-bU86T62306g"]

T = {
"es": {
 "path": "/", "html_lang": "es", "other": "eu",
 "title": "Kimu Txalaparta · Txalaparta Euskadi | Conciertos",
 "desc": "Kimu Txalaparta: txalaparta Euskadi, inmersión txalaparta y conciertos para instituciones y festivales. Contratación: Musubigara®.",
 "keywords": "txalaparta, txalaparta Euskadi, inmersión txalaparta, inmersión cultural txalaparta, turismo sostenible Euskadi, cultura vasca, Kimu Txalaparta, conciertos de txalaparta",
 "h1": "Kimu Txalaparta — Txalaparta Euskadi e inmersión txalaparta",
 "skip": "Saltar al contenido",
 "nav": [("kimu","Kimu"),("biografia","Biografía"),("propuesta","Propuesta"),("multimedia","Multimedia"),("colaboraciones","Colaboraciones"),("contacto","Contacto")],
 "menu_open": "Abrir menú", "menu_close": "Cerrar menú", "lang_label": "Idioma",
 "newtab": "se abre en una pestaña nueva",
 "hero_box": "Txalaparta en madera y en piedra. Música ancestral vasca, creación de hoy. <em>Kimu</em> significa «brote»: la tradición, en simbiosis con la modernidad, que se renueva con cada concierto.",
 "hero_side": ["Conciertos, inmersión cultural y actuaciones didácticas para ayuntamientos, instituciones, festivales, asociaciones y agentes culturales.",
               "En euskera y en castellano. Gestión cultural y contratación: Musubigara®."],
 "cta_hire": "Contratar", "cta_watch": "Ver vídeos",
 "hero_cap": "Sergio y Nagore, en directo",
 "hero_alt": "Sergio y Nagore, de Kimu Txalaparta, tocando en directo",
 "ticker": "_Kimu Txalaparta_Zura eta harria_Madera y piedra_Txalaparta_",
 "nav_imm": "Inmersión Cultural",
 "imm_ticker": "_Inmersión Cultural_Turismo Sostenible_Txalaparta Euskadi_Cultura Vasca_",
 # 01
 "kimu_h": "Kimu",
 "kimu_box": "Somos Kimu Txalaparta: un grupo de Gipuzkoa que toca un instrumento peculiar de la cultura vasca —en madera y en piedra— y lo lleva más allá de la sidrería: a escenarios, festivales, plazas y cuevas.",
 "kimu_who": "La txalaparta se toca entre dos o tres músicos: se basa en una alternancia rítmica y un diálogo que se construye en directo. Nosotros partimos de ese diálogo tradicional, y lo abrimos a la melodía, a la creación propia y al encuentro con otras músicas.",
 "offer_show_label": "Espectáculo",
 "offer_show_desc": [
  "Kimu Berriak hace un recorrido por el espectacular desarrollo que ha tenido la txalaparta, desde sus formas tradicionales, mantenidas por las familias que conservaron la tradición a principios de la década de los 60, hasta las complejas composiciones contemporáneas. Tomando como fuente sonora maderas, piedras, silestones y metal, intercalaremos variados ritmos, armonías y melodías.",
  "El espectador no quedará indiferente ante la fuerza de la muestra musical que desplegamos sobre el escenario. Contemplará una selección de obras tradicionales y de composición propia. Las potentes bases rítmicas de la madera y las cristalinas melodías y armonías de nuestras piedras sonoras lo transportarán a un mundo sonoro mágico.",
 ],
 "offers_k": "¿Qué ofrecemos?",
 "offer_featured": "Proyecto Novedoso",
 "offers": [
  ("Concierto", "Repertorio propio y tradicional para escenarios, festivales y fiestas. Para más de 100 personas, con una sonorización sencilla."),
  ("Inmersión cultural", "Turismo sostenible y 100 % acústico para menos de 100 personas: vive de cerca la txalaparta, instrumento emblemático de la cultura vasca."),
  ("Actuación didáctica", "Para centros educativos, asociaciones y programas culturales: historia, técnica y juego rítmico con el público."),
  ("Eventos y protocolo", "Congresos, recepciones institucionales, homenajes, bodas y celebraciones que piden un momento con identidad."),
 ],
 "why_h": "¿Por qué Kimu?",
 "why": [
  "Dos instrumentos, dos paisajes sonoros: la madera, potente y festiva; la piedra, melódica y sorprendente.",
  "Tradición y creación propia: de los ritmos de siempre a versiones inesperadas, de Einaudi al Tetris.",
  "Más de una década de trayectoria, en Euskal Herria y en escenarios como Manila, Managua o Budapest.",
  "Formato adaptable y logística ligera: acústico en salas pequeñas y un rider sencillo para grandes aforos.",
  "Mediación en euskera y en castellano: contamos al público de dónde viene la txalaparta y cómo se toca.",
  "Un único interlocutor: Musubigara® se ocupa de la contratación, la documentación y la coordinación técnica.",
  "¿Buscas gestión cultural para tu festival, institución o proyecto artístico? Musubigara® ofrece consultoría y representación artística más allá de Kimu Txalaparta.",
 ],
 "col_note": "Toda la gestión institucional y la contratación de Kimu Txalaparta las coordina Musubigara®, consultoría de gestión cultural.",
 "foot_mgmt_desc": "Consultoría de gestión cultural",
 # 02
 "bio_h": "Biografía",
 "bio": [
  "Kimu nace en 2012, después de años tocando juntos, con una pregunta: ¿hasta dónde puede llegar la txalaparta? El grupo se propuso explorar las posibilidades rítmicas, armónicas y melódicas de un instrumento que nació en el caserío, ligado a las labores del campo y a la fiesta de la sidra, y que a mediados del siglo XX estuvo a punto de desaparecer. En septiembre de 2016 presentó <em>Kimu</em>, su primer disco, concebido con la txalaparta como instrumento solista.",
  "Desde entonces el proyecto ha crecido en dos direcciones: hacia la piedra, una txalaparta capaz de construir melodías, y hacia lugares que suenan por sí mismos, como la mina de Arditurri en Oiartzun o las cuevas de Isturitz. Sus videoclips y sus versiones con arpa o de músicas populares han acercado la txalaparta a públicos nuevos, y sus conciertos la han llevado de Donostia y del festival Errobiko a ciudades como Manila, Managua o Budapest.",
 ],
 "bio_alt": "Kimu Txalaparta tocando la txalaparta de madera en un escenario",
 "facts": [("2012","Nace Kimu"),("2016","Primer disco, «Kimu»"),("2","Txalapartas: madera y piedra"),("3","Continentes")],
 # 03
 "prop_h": "Propuesta artística",
 "spec": [("Músicos en escena", "2"),("Instrumentos","Txalaparta de madera y de piedra"),("Duración", "60–75 min"),("Idiomas","Euskera, castellano, inglés y francés")],
 "instr": [
  ("v-wCQIxSptv14", "Txalaparta de madera", "Tablones de madera sobre caballetes, golpeados con makilas. Es la txalaparta clásica: potente, rítmica y festiva, la que llamaba a la gente cuando la sidra estaba lista.", "Txalaparta de madera tocada a dúo"),
  ("v-bU86T62306g", "Txalaparta de piedra", "Losas de piedra afinadas que suman notas al ritmo. Permite construir melodías y abre la txalaparta a repertorios nuevos y a diálogos con otros instrumentos.", "Txalaparta de piedra tocada en una iglesia"),
 ],
 "rider_h": "Requerimientos técnicos",
 "rider": [
  "<strong>Salas de hasta 100 personas</strong> (formato de inmersión cultural): no hace falta sonorizar. La txalaparta de madera y la de piedra suenan con bastantes decibelios.",
  "<strong>Salas grandes, exteriores y festivales</strong> (más de 100 personas): conviene sonorizar. Basta con 6 micrófonos SM57 con pies de micro bajos (uno de ellos para presentar) y 2 monitores.",
 ],
 "rider_dl": "Descargar rider (PDF)", "rider_note": "Rider técnico con necesidades de sonido y escenario. Para cualquier duda técnica, escríbenos.",
 # 04
 "mm_h": "Multimedia",
 "videos_h": "Vídeos", "videos_more": "Canal de YouTube",
 "yt_note": "Los vídeos se cargan desde YouTube (modo de privacidad mejorada) solo cuando pulsas «play».",
 "play": "Reproducir vídeo",
 "listen_h": "Escucha", "listen_txt": "Escucha a Kimu Txalaparta en Spotify.", "listen_btn": "Abrir Spotify",
 "photos_h": "Fotos", "photo_alt": "Kimu Txalaparta en directo",
 "ig_h": "Instagram", "ig_txt": "Ensayos, conciertos y lo que pasa entre bambalinas.",
 # 05
 "col_h": "Colaboraciones",
 "col_lead": "Ayuntamientos, instituciones, festivales, asociaciones y medios con los que hemos compartido escenario y proyectos.",
 "col_names": ["Festival Errobiko", "Mikrofilm Festival", "France Bleu Pays Basque", "Mercado de la Bretxa (Donostia)"],
 "col_end": ", entre otros.",
 # 06
 "con_h": "Contacto",
 "con_box": "¿Programas una temporada, un festival o un evento institucional? Cuéntanos fecha, lugar y aforo y te enviamos propuesta y presupuesto.",
 "con_mgmt": "Gestión cultural y contratación", "con_wa": "Escribir por WhatsApp",
 "f": {"name":"Nombre y apellidos","org":"Entidad (ayuntamiento, festival, asociación…)","email":"Correo electrónico","phone":"Teléfono (opcional)",
       "type":"Tipo de actuación","types":["Concierto","Inmersión cultural (menos de 100 personas)","Actuación didáctica","Evento o protocolo","Otro"],
       "date":"Fecha y lugar previstos","cap":"Aforo aproximado","msg":"Mensaje",
       "consent":'He leído la <a href="/privacidad/">política de privacidad</a> y acepto que se usen mis datos para responder a mi solicitud.',
       "send":"Enviar solicitud"},
 "wa_text": "Hola, quiero información para contratar a Kimu Txalaparta",
 "cta_float": "Hablemos",
 "foot_mgmt": "Gestión cultural y contratación:", "legal": "Aviso legal", "privacy": "Política de privacidad",
 "legal_path": "/aviso-legal/", "privacy_path": "/privacidad/", "thanks_path": "/gracias/",
 "thanks_h": "Gracias", "thanks_p": "Hemos recibido tu solicitud. Te responderemos en breve desde ignacio@musubigara.org.", "back": "Volver a la web",
 "nf_h": "Página no encontrada", "nf_p": "Esta página no existe o ha cambiado de sitio.",
},
"eu": {
 "path": "/eu/", "html_lang": "eu", "other": "es",
 "title": "Kimu Txalaparta · Txalaparta Euskadin · Kontzertuak eta kontratazioa",
 "desc": "Kimu Txalaparta: txalaparta Euskadin (zura eta harria), Donostiatik. Kontzertuak, murgiltze kulturala (txalaparta esperientzia) eta emanaldi pedagogikoak udal, erakunde, jaialdi eta elkarteentzat. Kontratazioa: Musubigara®.",
 "keywords": "txalaparta, txalaparta Euskadi, murgiltze kulturala txalaparta, Kimu Txalaparta, txalaparta kontzertuak",
 "skip": "Edukira joan",
 "nav": [("kimu","Kimu"),("biografia","Biografia"),("propuesta","Proposamena"),("multimedia","Multimedia"),("colaboraciones","Lankidetzak"),("contacto","Harremana")],
 "menu_open": "Menua ireki", "menu_close": "Menua itxi", "lang_label": "Hizkuntza",
 "newtab": "fitxa berri batean irekitzen da",
 "hero_box": "Zurezko eta harrizko txalaparta. Antzinako euskal musika, gaur egungo sorkuntza. <em>Kimu</em>: tradizioa, modernitatearekin bat eginda, kontzertu bakoitzean berritzen dena.",
 "hero_side": ["Kontzertuak, murgiltze kulturala eta emanaldi pedagogikoak udal, erakunde, jaialdi, elkarte eta kultur eragileentzat.",
               "Euskaraz eta gaztelaniaz. Kultur kudeaketa eta kontratazioa: Musubigara®."],
 "cta_hire": "Kontratatu", "cta_watch": "Bideoak ikusi",
 "hero_cap": "Sergio eta Nagore, zuzenean",
 "hero_alt": "Sergio eta Nagore, Kimu Txalapartakoak, zuzenean jotzen",
 "ticker": "_Kimu Txalaparta_Zura eta harria_Madera y piedra_Txalaparta_",
 "nav_imm": "Murgiltze Kulturala",
 "imm_ticker": "_Murgiltze Kulturala_Turismo Jasangarria_Txalaparta Euskadin_Euskal Kultura_",
 "kimu_h": "Kimu",
 "kimu_box": "Kimu Txalaparta gara: Gipuzkoako talde bat, euskal kulturako musika-tresna berezi bat jotzen duena —zurezkoa eta harrizkoa— eta sagardotegitik haratago eramaten duena: agertokietara, jaialdietara, plazetara eta kobazuloetara.",
 "kimu_who": "Txalaparta bi edo hiru musikariren artean jotzen da: erritmo-txandaketan eta zuzenean eraikitzen den elkarrizketan oinarritzen da. Guk elkarrizketa tradizional horretatik abiatuta, melodiara, sorkuntza propiora eta beste musika batzuekiko topaketara zabaltzen dugu.",
 "offer_show_label": "Ikuskizuna",
 "offer_show_desc": [
  "Kimu Berriak ikuskizunak txalapartak izan duen garapen ikusgarriaren errepasoa egiten du: 60ko hamarkadaren hasieran tradizioa bizirik mantendu zuten familien forma tradizionaletatik, gaur egungo konposizio konplexuetaraino. Soinu-iturri gisa zura, harria, silestonea eta metala hartuta, erritmo, harmonia eta melodia askotarikoak tartekatuko ditugu.",
  "Ikusleak ez du inor axolagabe utziko agertokian zabaltzen dugun erakustaldi musikalaren indarrak. Lan tradizionalen eta sorkuntza propioko lanen bilduma bat ikusiko du. Zuraren erritmo-base indartsuek eta gure harri soinudunen melodia eta harmonia kristalinoek Mundu Soinudun Magiko batera eramango dute.",
 ],
 "offers_k": "Zer eskaintzen dugu?",
 "offer_featured": "Proiektu Berritzailea",
 "offers": [
  ("Kontzertua", "Errepertorio propioa eta tradizionala agertoki, jaialdi eta jaietarako. 100 pertsonatik gora, soinu-sistema sinple batekin."),
  ("Murgiltze kulturala", "Turismo jasangarria eta % 100 akustikoa, 100 pertsonatik beherako taldeentzat: bizi hurbiletik txalaparta, euskal kulturaren tresnarik enblematikoenetako bat."),
  ("Emanaldi pedagogikoa", "Ikastetxe, elkarte eta kultur programetarako: historia, teknika eta jolas erritmikoa publikoarekin."),
  ("Ekitaldiak eta protokoloa", "Kongresuak, harrera instituzionalak, omenaldiak, ezkontzak eta nortasuna behar duten ospakizunak."),
 ],
 "why_h": "Zergatik Kimu?",
 "why": [
  "Bi tresna, bi soinu-paisaia: zura, indartsua eta jaiotsua; harria, melodikoa eta harrigarria.",
  "Tradizioa eta sorkuntza propioa: betiko erritmoetatik ustekabeko bertsioetara, Einauditik Tetrisera.",
  "Hamarkada bat baino gehiagoko ibilbidea, Euskal Herrian eta Manila, Managua edo Budapest bezalako agertokietan.",
  "Formatu egokigarria eta logistika arina: akustikoa areto txikietan eta rider sinplea edukiera handietarako.",
  "Bitartekaritza euskaraz eta gaztelaniaz: txalaparta nondik datorren eta nola jotzen den kontatzen diogu publikoari.",
  "Solaskide bakarra: Musubigara®-k kudeatzen ditu kontratazioa, dokumentazioa eta koordinazio teknikoa.",
  "Zure jaialdi edo erakundearentzat kultur kudeaketan aholkularitza behar duzu? Musubigara®-k aholkularitza eta ordezkaritza artistikoa eskaintzen ditu Kimu Txalapartatik harago.",
 ],
 "col_note": "Kimu Txalapartaren kudeaketa instituzional eta kontratazio guztia Musubigara®-k koordinatzen du, kultur kudeaketako aholkularitzak.",
 "foot_mgmt_desc": "Kultur kudeaketako aholkularitza",
 "bio_h": "Biografia",
 "bio": [
  "Kimu 2012an sortu zen, urteetan elkarrekin jo ondoren, galdera batekin: noraino irits daiteke txalaparta? Taldeak tresnaren aukera erritmiko, harmoniko eta melodikoak arakatzeko helburua jarri zuen. Baserrian jaio zen tresna, landa-lanei eta sagardoaren jaiari lotua, eta XX. mendearen erdialdean galtzeko zorian egon zen. 2016ko irailean <em>Kimu</em> aurkeztu zuen, lehen diskoa, txalaparta bakarkako musika-tresna delarik.",
  "Harrezkero proiektua bi norabidetan hazi da: harrirantz, melodiak eraikitzeko gai den txalapartarantz, eta berez soinua duten lekuetarantz, hala nola Oiartzungo Arditurriko meategia edo Isturitzeko kobazuloak. Bideoklipek eta arparekin edo herri-musikekin egindako bertsioek txalaparta publiko berrietara hurbildu dute, eta kontzertuek Donostiatik eta Errobiko jaialditik Manila, Managua edo Budapest bezalako hirietara eraman dute.",
 ],
 "bio_alt": "Kimu Txalaparta zurezko txalaparta jotzen agertoki batean",
 "facts": [("2012","Kimu sortzen da"),("2016","Lehen diskoa, «Kimu»"),("2","Txalaparta: zura eta harria"),("3","Kontinente")],
 "prop_h": "Proposamen artistikoa",
 "spec": [("Musikariak agertokian", "2"),("Tresnak","Zurezko eta harrizko txalaparta"),("Iraupena", "60–75 min"),("Hizkuntzak","Euskara, gaztelania, ingelesa eta frantsesa")],
 "instr": [
  ("v-wCQIxSptv14", "Zurezko txalaparta", "Astoen gainean jarritako ohol luzeak, makilekin joak. Txalaparta klasikoa da: indartsua, erritmikoa eta jaiotsua, sagardoa prest zegoenean jendea deitzen zuena.", "Zurezko txalaparta binaka jotzen"),
  ("v-bU86T62306g", "Harrizko txalaparta", "Afinatutako harlauzak, erritmoari notak gehitzen dizkiotenak. Melodiak eraikitzeko aukera ematen du eta txalaparta errepertorio berrietara eta beste tresna batzuekiko elkarrizketara zabaltzen du.", "Harrizko txalaparta eliza batean jotzen"),
 ],
 "rider_h": "Behar teknikoak",
 "rider": [
  "<strong>100 pertsona arteko aretoak</strong> (murgiltze kulturaleko formatua): ez da soinu-sistemarik behar. Zurezko eta harrizko txalapartek dezibelio dezente ematen dituzte.",
  "<strong>Areto handiak, kanpoaldeak eta jaialdiak</strong> (100 pertsonatik gora): komeni da soinua jartzea. Nahikoa da 6 SM57 mikrofono oin baxuekin (horietako bat aurkezteko) eta 2 monitore.",
 ],
 "rider_dl": "Riderra deskargatu (PDF)", "rider_note": "Soinu- eta agertoki-beharrak biltzen dituen rider teknikoa. Zalantza teknikoren bat baduzu, idatzi iezaguzu.",
 "mm_h": "Multimedia",
 "videos_h": "Bideoak", "videos_more": "YouTube kanala",
 "yt_note": "Bideoak YouTubetik kargatzen dira (pribatutasun hobetuko moduan), «play» sakatzen duzunean bakarrik.",
 "play": "Bideoa erreproduzitu",
 "listen_h": "Entzun", "listen_txt": "Entzun Kimu Txalaparta Spotifyn.", "listen_btn": "Spotify ireki",
 "photos_h": "Argazkiak", "photo_alt": "Kimu Txalaparta zuzenean",
 "ig_h": "Instagram", "ig_txt": "Entseguak, kontzertuak eta agertoki atzean gertatzen dena.",
 "col_h": "Lankidetzak",
 "col_lead": "Agertokia eta proiektuak partekatu ditugun udal, erakunde, jaialdi, elkarte eta hedabideak.",
 "col_names": ["Errobiko Festibala", "Mikrofilm Festival", "France Bleu Pays Basque", "Bretxako azoka (Donostia)"],
 "col_end": ", besteak beste.",
 "con_h": "Harremana",
 "con_box": "Denboraldi bat, jaialdi bat edo ekitaldi instituzional bat antolatzen ari zara? Kontaiguzu data, lekua eta edukiera, eta proposamena eta aurrekontua bidaliko dizkizugu.",
 "con_mgmt": "Kultur kudeaketa eta kontratazioa", "con_wa": "WhatsAppez idatzi",
 "f": {"name":"Izen-abizenak","org":"Erakundea (udala, jaialdia, elkartea…)","email":"Helbide elektronikoa","phone":"Telefonoa (aukerakoa)",
       "type":"Emanaldi mota","types":["Kontzertua","Murgiltze kulturala (100 pertsonatik behera)","Emanaldi pedagogikoa","Ekitaldia edo protokoloa","Beste bat"],
       "date":"Aurreikusitako data eta lekua","cap":"Gutxi gorabeherako edukiera","msg":"Mezua",
       "consent":'<a href="/eu/pribatutasun-politika/">Pribatutasun-politika</a> irakurri dut eta onartzen dut nire datuak eskaerari erantzuteko erabiltzea.',
       "send":"Eskaera bidali"},
 "wa_text": "Kaixo, Kimu Txalaparta kontratatzeko informazioa nahi nuke",
 "cta_float": "Hitz egin dezagun",
 "foot_mgmt": "Kultur kudeaketa eta kontratazioa:", "legal": "Lege-oharra", "privacy": "Pribatutasun-politika",
 "legal_path": "/eu/lege-oharra/", "privacy_path": "/eu/pribatutasun-politika/", "thanks_path": "/eu/eskerrik-asko/",
 "thanks_h": "Eskerrik asko", "thanks_p": "Zure eskaera jaso dugu. Laster erantzungo dizugu ignacio@musubigara.org helbidetik.", "back": "Webgunera itzuli",
 "nf_h": "Ez da orria aurkitu", "nf_p": "Orri hau ez dago edo lekuz aldatu da.",
},
"en": {
 "path": "/en/", "html_lang": "en",
 "title": "Kimu Txalaparta · Basque Txalaparta | Concerts",
 "desc": "Kimu Txalaparta: Basque txalaparta, cultural immersion and concerts for institutions and festivals. Booking: Musubigara®.",
 "keywords": "txalaparta, Basque txalaparta, txalaparta immersion, cultural immersion txalaparta, sustainable tourism Basque Country, Basque culture, Kimu Txalaparta, txalaparta concerts",
 "skip": "Skip to content",
 "nav": [("kimu","Kimu"),("biografia","Biography"),("propuesta","Proposal"),("multimedia","Multimedia"),("colaboraciones","Collaborations"),("contacto","Contact")],
 "menu_open": "Open menu", "menu_close": "Close menu", "lang_label": "Language",
 "newtab": "opens in a new tab",
 "hero_box": "Txalaparta in wood and in stone. Ancestral Basque music, created today. <em>Kimu</em> means «sprout»: tradition, in symbiosis with modernity, renewed with every concert.",
 "hero_side": ["Concerts, cultural immersion and educational performances for town councils, institutions, festivals, associations and cultural bodies.",
               "In Basque and in Spanish. Cultural management and booking: Musubigara®."],
 "cta_hire": "Book us", "cta_watch": "Watch videos",
 "hero_cap": "Sergio and Nagore, live",
 "hero_alt": "Sergio and Nagore, of Kimu Txalaparta, playing live",
 "ticker": "_Kimu Txalaparta_Wood and stone_Zura eta harria_Txalaparta_",
 "nav_imm": "Cultural Immersion",
 "imm_ticker": "_Cultural Immersion_Sustainable Tourism_Basque Txalaparta_Basque Culture_",
 "kimu_h": "Kimu",
 "kimu_box": "We are Kimu Txalaparta, a group from Gipuzkoa who play a distinctive instrument of Basque culture —in wood and in stone— and take it beyond the cider house: to stages, festivals, squares and caves.",
 "kimu_who": "The txalaparta is played by two or three musicians: it is built on a rhythmic alternation and a dialogue created live. We start from that traditional dialogue and open it up to melody, to our own creation and to encounters with other music.",
 "offers_k": "What do we offer?",
 "offer_featured": "Novel Project",
 "offer_show_label": "Show",
 "offer_show_desc": [
  "Kimu Berriak traces the remarkable development of the txalaparta, from its traditional forms, kept alive by the families who preserved the tradition in the early 1960s, to today's complex contemporary compositions. Using wood, stone, engineered stone and metal as our sound sources, we weave together a variety of rhythms, harmonies and melodies.",
  "Audiences will not remain indifferent to the power of the musical display we unfold on stage. They will witness a selection of traditional pieces alongside our own compositions. The powerful rhythmic foundations of the wood and the crystalline melodies and harmonies of our stone instruments will carry them into a magical world of sound.",
 ],
 "offers": [
  ("Concert", "Our own and traditional repertoire for stages, festivals and local celebrations. For more than 100 people, with simple sound reinforcement."),
  ("Cultural immersion", "Sustainable tourism, 100% acoustic, for fewer than 100 people: experience the txalaparta, an emblematic instrument of Basque culture, up close."),
  ("Educational performance", "For schools, associations and cultural programmes: history, technique and rhythmic play with the audience."),
  ("Events and protocol", "Conferences, institutional receptions, tributes, weddings and celebrations that call for a moment with real identity."),
 ],
 "why_h": "Why Kimu?",
 "why": [
  "Two instruments, two soundscapes: wood, powerful and festive; stone, melodic and surprising.",
  "Tradition and original creation: from age-old rhythms to unexpected versions, from Einaudi to Tetris.",
  "Over a decade of experience, across the Basque Country and on stages such as Manila, Managua or Budapest.",
  "Adaptable format and light logistics: acoustic in small venues and a simple rider for large audiences.",
  "Mediation in Basque and Spanish: we tell the audience where the txalaparta comes from and how it is played.",
  "A single point of contact: Musubigara® handles booking, paperwork and technical coordination.",
  "Looking for cultural management for your festival, institution or artistic project? Musubigara® offers consultancy and artistic representation beyond Kimu Txalaparta.",
 ],
 "col_note": "All institutional management and booking of Kimu Txalaparta is coordinated by Musubigara®, cultural management consultancy.",
 "foot_mgmt_desc": "Cultural management consultancy",
 "bio_h": "Biography",
 "bio": [
  "Kimu was born in 2012, after years of playing together, with one question: how far can the txalaparta go? The group set out to explore the rhythmic, harmonic and melodic possibilities of an instrument born on the farmstead, tied to fieldwork and the cider festival, which by the mid-20th century had come close to disappearing. In September 2016 it released <em>Kimu</em>, its first album, conceived with the txalaparta as a solo instrument.",
  "Since then the project has grown in two directions: towards stone, a txalaparta capable of building melodies, and towards places that resonate by themselves, such as the Arditurri mine in Oiartzun or the Isturitz caves. Its music videos and its versions with harp or of popular tunes have brought the txalaparta to new audiences, and its concerts have taken it from Donostia and the Errobi festival to cities such as Manila, Managua or Budapest.",
 ],
 "bio_alt": "Kimu Txalaparta playing the wooden txalaparta on stage",
 "facts": [("2012","Kimu is born"),("2016","First album, «Kimu»"),("2","Txalapartas: wood and stone"),("3","Continents")],
 "prop_h": "Artistic proposal",
 "spec": [("Musicians on stage", "2"),("Instruments","Wooden and stone txalaparta"),("Duration", "60–75 min"),("Languages","Basque, Spanish, English and French")],
 "instr": [
  ("v-wCQIxSptv14", "Wooden txalaparta", "Wooden planks set on trestles, struck with makilak (sticks). This is the classic txalaparta: powerful, rhythmic and festive, the one that used to call people together when the cider was ready.", "Wooden txalaparta played by two musicians"),
  ("v-bU86T62306g", "Stone txalaparta", "Tuned stone slabs that add notes to the rhythm. It makes it possible to build melodies and opens the txalaparta up to new repertoires and dialogues with other instruments.", "Stone txalaparta played in a church"),
 ],
 "rider_h": "Technical requirements",
 "rider": [
  "<strong>Venues for up to 100 people</strong> (cultural immersion format): no sound reinforcement is needed. The wooden and stone txalaparta carry plenty of volume on their own.",
  "<strong>Large venues, outdoor spaces and festivals</strong> (over 100 people): sound reinforcement is recommended. 6 SM57 microphones on low stands (one for introductions) and 2 monitors are enough.",
 ],
 "rider_dl": "Download rider (PDF)", "rider_note": "Technical rider with sound and stage requirements. For any technical questions, write to us.",
 "mm_h": "Multimedia",
 "videos_h": "Videos", "videos_more": "YouTube channel",
 "yt_note": "Videos load from YouTube (privacy-enhanced mode) only once you press «play».",
 "play": "Play video",
 "listen_h": "Listen", "listen_txt": "Listen to Kimu Txalaparta on Spotify.", "listen_btn": "Open Spotify",
 "photos_h": "Photos", "photo_alt": "Kimu Txalaparta live",
 "ig_h": "Instagram", "ig_txt": "Rehearsals, concerts and what happens backstage.",
 "col_h": "Collaborations",
 "col_lead": "Town councils, institutions, festivals, associations and media we have shared stages and projects with.",
 "col_names": ["Errobi Festival", "Mikrofilm Festival", "France Bleu Pays Basque", "La Bretxa Market (Donostia)"],
 "col_end": ", among others.",
 "con_h": "Contact",
 "con_box": "Programming a season, a festival or an institutional event? Tell us the date, place and expected audience and we will send you a proposal and a quote.",
 "con_mgmt": "Cultural management and booking", "con_wa": "Write on WhatsApp",
 "f": {"name":"Full name","org":"Organisation (town council, festival, association…)","email":"Email address","phone":"Phone (optional)",
       "type":"Type of performance","types":["Concert","Cultural immersion (fewer than 100 people)","Educational performance","Event or protocol","Other"],
       "date":"Expected date and place","cap":"Approximate audience size","msg":"Message",
       "consent":'I have read the <a href="/en/privacy-policy/">privacy policy</a> and agree to my data being used to respond to my enquiry.',
       "send":"Send request"},
 "wa_text": "Hello, I'd like information about booking Kimu Txalaparta",
 "cta_float": "Let's talk",
 "foot_mgmt": "Cultural management and booking:", "legal": "Legal notice", "privacy": "Privacy policy",
 "legal_path": "/en/legal-notice/", "privacy_path": "/en/privacy-policy/", "thanks_path": "/en/thank-you/",
 "thanks_h": "Thank you", "thanks_p": "We have received your request. We will get back to you shortly from ignacio@musubigara.org.", "back": "Back to the site",
 "nf_h": "Page not found", "nf_p": "This page does not exist or has moved.",
},
"fr": {
 "path": "/fr/", "html_lang": "fr",
 "title": "Kimu Txalaparta · Txalaparta basque | Concerts",
 "desc": "Kimu Txalaparta : txalaparta basque, immersion culturelle et concerts pour institutions et festivals. Booking : Musubigara®.",
 "keywords": "txalaparta, txalaparta basque, immersion txalaparta, immersion culturelle txalaparta, tourisme durable Pays Basque, culture basque, Kimu Txalaparta, concerts de txalaparta",
 "skip": "Aller au contenu",
 "nav": [("kimu","Kimu"),("biografia","Biographie"),("propuesta","Proposition"),("multimedia","Multimédia"),("colaboraciones","Collaborations"),("contacto","Contact")],
 "menu_open": "Ouvrir le menu", "menu_close": "Fermer le menu", "lang_label": "Langue",
 "newtab": "s'ouvre dans un nouvel onglet",
 "hero_box": "Txalaparta en bois et en pierre. Musique ancestrale basque, création d'aujourd'hui. <em>Kimu</em> signifie « pousse » : la tradition, en symbiose avec la modernité, qui se renouvelle à chaque concert.",
 "hero_side": ["Concerts, immersion culturelle et spectacles pédagogiques pour mairies, institutions, festivals, associations et acteurs culturels.",
               "En basque et en espagnol. Gestion culturelle et booking : Musubigara®."],
 "cta_hire": "Nous engager", "cta_watch": "Voir les vidéos",
 "hero_cap": "Sergio et Nagore, en concert",
 "hero_alt": "Sergio et Nagore, de Kimu Txalaparta, jouant en direct",
 "ticker": "_Kimu Txalaparta_Bois et pierre_Zura eta harria_Txalaparta_",
 "nav_imm": "Immersion Culturelle",
 "imm_ticker": "_Immersion Culturelle_Tourisme Durable_Txalaparta Basque_Culture Basque_",
 "kimu_h": "Kimu",
 "kimu_box": "Nous sommes Kimu Txalaparta, un groupe du Gipuzkoa qui joue d'un instrument singulier de la culture basque —en bois et en pierre— et l'emmène au-delà de la cidrerie : sur les scènes, dans les festivals, les places et les grottes.",
 "kimu_who": "La txalaparta se joue à deux ou trois musiciens : elle repose sur une alternance rythmique et un dialogue qui se construit en direct. Nous partons de ce dialogue traditionnel pour l'ouvrir à la mélodie, à la création propre et à la rencontre avec d'autres musiques.",
 "offers_k": "Que proposons-nous ?",
 "offer_featured": "Projet Novateur",
 "offer_show_label": "Spectacle",
 "offer_show_desc": [
  "Kimu Berriak retrace le parcours remarquable qu'a connu la txalaparta, de ses formes traditionnelles, préservées par les familles qui ont conservé cette tradition au début des années 1960, jusqu'aux compositions contemporaines les plus complexes. En prenant pour sources sonores le bois, la pierre, la pierre composite et le métal, nous entrelaçons des rythmes, des harmonies et des mélodies variés.",
  "Le spectateur ne restera pas indifférent face à la force du spectacle musical que nous déployons sur scène. Il découvrira une sélection d'œuvres traditionnelles et de compositions propres. Les puissantes bases rythmiques du bois et les mélodies et harmonies cristallines de nos pierres sonores l'emporteront dans un monde sonore magique.",
 ],
 "offers": [
  ("Concert", "Répertoire propre et traditionnel pour scènes, festivals et fêtes locales. Pour plus de 100 personnes, avec une sonorisation simple."),
  ("Immersion culturelle", "Tourisme durable et 100 % acoustique, pour moins de 100 personnes : vivez de près la txalaparta, instrument emblématique de la culture basque."),
  ("Spectacle pédagogique", "Pour établissements scolaires, associations et programmes culturels : histoire, technique et jeu rythmique avec le public."),
  ("Événements et protocole", "Congrès, réceptions institutionnelles, hommages, mariages et célébrations qui demandent un moment porteur d'identité."),
 ],
 "why_h": "Pourquoi Kimu ?",
 "why": [
  "Deux instruments, deux paysages sonores : le bois, puissant et festif ; la pierre, mélodique et surprenante.",
  "Tradition et création propre : des rythmes de toujours à des versions inattendues, d'Einaudi à Tetris.",
  "Plus d'une décennie de parcours, au Pays Basque et sur des scènes comme Manille, Managua ou Budapest.",
  "Format adaptable et logistique légère : acoustique dans les petites salles et une fiche technique simple pour les grandes jauges.",
  "Médiation en basque et en espagnol : nous racontons au public d'où vient la txalaparta et comment elle se joue.",
  "Un seul interlocuteur : Musubigara® s'occupe du booking, des démarches et de la coordination technique.",
  "Vous cherchez une gestion culturelle pour votre festival, votre institution ou votre projet artistique ? Musubigara® propose conseil et représentation artistique au-delà de Kimu Txalaparta.",
 ],
 "col_note": "Toute la gestion institutionnelle et le booking de Kimu Txalaparta sont coordonnés par Musubigara®, conseil en gestion culturelle.",
 "foot_mgmt_desc": "Conseil en gestion culturelle",
 "bio_h": "Biographie",
 "bio": [
  "Kimu naît en 2012, après des années à jouer ensemble, avec une question : jusqu'où peut aller la txalaparta ? Le groupe s'est donné pour mission d'explorer les possibilités rythmiques, harmoniques et mélodiques d'un instrument né dans le caserío, lié aux travaux des champs et à la fête du cidre, et qui avait bien failli disparaître au milieu du XXe siècle. En septembre 2016, il sort <em>Kimu</em>, son premier disque, conçu avec la txalaparta comme instrument soliste.",
  "Depuis, le projet a grandi dans deux directions : vers la pierre, une txalaparta capable de construire des mélodies, et vers des lieux qui résonnent par eux-mêmes, comme la mine d'Arditurri à Oiartzun ou les grottes d'Isturitz. Ses clips vidéo et ses versions à la harpe ou de musiques populaires ont rapproché la txalaparta de nouveaux publics, et ses concerts l'ont menée de Donostia et du festival Errobi à des villes comme Manille, Managua ou Budapest.",
 ],
 "bio_alt": "Kimu Txalaparta jouant la txalaparta en bois sur scène",
 "facts": [("2012","Naissance de Kimu"),("2016","Premier disque, « Kimu »"),("2","Txalapartas : bois et pierre"),("3","Continents")],
 "prop_h": "Proposition artistique",
 "spec": [("Musiciens sur scène", "2"),("Instruments","Txalaparta en bois et en pierre"),("Durée", "60–75 min"),("Langues","Basque, espagnol, anglais et français")],
 "instr": [
  ("v-wCQIxSptv14", "Txalaparta en bois", "Des planches de bois posées sur des tréteaux, frappées avec des makilak (bâtons). C'est la txalaparta classique : puissante, rythmique et festive, celle qui appelait les gens quand le cidre était prêt.", "Txalaparta en bois jouée à deux"),
  ("v-bU86T62306g", "Txalaparta en pierre", "Des dalles de pierre accordées qui ajoutent des notes au rythme. Elle permet de construire des mélodies et ouvre la txalaparta à de nouveaux répertoires et à des dialogues avec d'autres instruments.", "Txalaparta en pierre jouée dans une église"),
 ],
 "rider_h": "Fiche technique",
 "rider": [
  "<strong>Salles jusqu'à 100 personnes</strong> (format immersion culturelle) : pas besoin de sonorisation. La txalaparta en bois et en pierre porte déjà beaucoup de décibels.",
  "<strong>Grandes salles, extérieurs et festivals</strong> (plus de 100 personnes) : il est préférable de sonoriser. 6 microphones SM57 sur pieds bas (dont un pour les présentations) et 2 retours suffisent.",
 ],
 "rider_dl": "Télécharger la fiche technique (PDF)", "rider_note": "Fiche technique avec les besoins en son et en scène. Pour toute question technique, écrivez-nous.",
 "mm_h": "Multimédia",
 "videos_h": "Vidéos", "videos_more": "Chaîne YouTube",
 "yt_note": "Les vidéos se chargent depuis YouTube (mode confidentialité renforcée) seulement lorsque vous appuyez sur « lecture ».",
 "play": "Lire la vidéo",
 "listen_h": "Écouter", "listen_txt": "Écoutez Kimu Txalaparta sur Spotify.", "listen_btn": "Ouvrir Spotify",
 "photos_h": "Photos", "photo_alt": "Kimu Txalaparta en concert",
 "ig_h": "Instagram", "ig_txt": "Répétitions, concerts et les coulisses.",
 "col_h": "Collaborations",
 "col_lead": "Mairies, institutions, festivals, associations et médias avec qui nous avons partagé scènes et projets.",
 "col_names": ["Festival Errobi", "Mikrofilm Festival", "France Bleu Pays Basque", "Marché de la Bretxa (Donostia)"],
 "col_end": ", entre autres.",
 "con_h": "Contact",
 "con_box": "Vous programmez une saison, un festival ou un événement institutionnel ? Indiquez-nous la date, le lieu et la jauge prévue, et nous vous enverrons une proposition et un devis.",
 "con_mgmt": "Gestion culturelle et booking", "con_wa": "Écrire sur WhatsApp",
 "f": {"name":"Nom et prénom","org":"Structure (mairie, festival, association…)","email":"Adresse e-mail","phone":"Téléphone (facultatif)",
       "type":"Type de prestation","types":["Concert","Immersion culturelle (moins de 100 personnes)","Spectacle pédagogique","Événement ou protocole","Autre"],
       "date":"Date et lieu prévus","cap":"Jauge approximative","msg":"Message",
       "consent":'J\'ai lu la <a href="/fr/politique-de-confidentialite/">politique de confidentialité</a> et j\'accepte que mes données soient utilisées pour répondre à ma demande.',
       "send":"Envoyer la demande"},
 "wa_text": "Bonjour, je souhaite des informations pour engager Kimu Txalaparta",
 "cta_float": "Discutons-en",
 "foot_mgmt": "Gestion culturelle et booking :", "legal": "Mentions légales", "privacy": "Politique de confidentialité",
 "legal_path": "/fr/mentions-legales/", "privacy_path": "/fr/politique-de-confidentialite/", "thanks_path": "/fr/merci/",
 "thanks_h": "Merci", "thanks_p": "Nous avons bien reçu votre demande. Nous vous répondrons sous peu depuis ignacio@musubigara.org.", "back": "Retour au site",
 "nf_h": "Page introuvable", "nf_p": "Cette page n'existe pas ou a changé d'adresse.",
},
}
T["es"]["ticker"] = "_Kimu Txalaparta_Madera y piedra_Zura eta harria_Txalaparta_"
T["eu"]["ticker"] = "_Kimu Txalaparta_Zura eta harria_Madera y piedra_Txalaparta_"

LANGS = ["eu", "es", "en", "fr"]  # orden de aparición en el selector de idioma
LANG_LABEL = {"eu": "Eus", "es": "Cast", "en": "Eng", "fr": "Fr"}
LANG_LOCALE = {"es": "es_ES", "eu": "eu_ES", "en": "en_US", "fr": "fr_FR"}

def wa(t):
    from urllib.parse import quote
    return f"https://wa.me/{WA_NUM}?text={quote(t['wa_text'])}"

def social(t):
    items = [(IG,"ig","Instagram"),(YT,"yt","YouTube"),(SPOTIFY,"sp","Spotify"),(FB,"fb","Facebook"),(wa(t),"wa","WhatsApp")]
    return '<ul class="social">' + "".join(
        f'<li><a href="{e(u)}" target="_blank" rel="noopener" aria-label="{n} ({t["newtab"]})">{ICON[i]}</a></li>' for u,i,n in items) + "</ul>"

def lang_nav(t, paths):
    cur = t["html_lang"]
    links = []
    for lang in LANGS:
        cur_attr = ' aria-current="true"' if cur == lang else ""
        links.append(f'<a href="{paths[lang]}" hreflang="{lang}" lang="{lang}"{cur_attr}>{LANG_LABEL[lang]}</a>')
    return f'<nav class="lang" aria-label="{t["lang_label"]}">' + " _ ".join(links) + "</nav>"

def nav(t, prefix=""):
    items = "".join(
        f'<li><a href="{prefix}#{i}"><sup>[0{n}]</sup>{e(l)}</a></li>' for n,(i,l) in enumerate(t["nav"], start=1))
    items += f'<li><a class="nav-feat" href="{INMERSION_PATH[t["html_lang"]]}">{e(t["nav_imm"])}</a></li>'
    return '<ul class="nav">' + items + "</ul>"

def head(t, title, desc, canon, alt_paths, extra="", noindex=False):
    robots = '<meta name="robots" content="noindex">' if noindex else ""
    og_img = f"{BASE}/img/og.jpg"
    hreflangs = "\n".join(f'<link rel="alternate" hreflang="{lang}" href="{BASE}{alt_paths[lang]}">' for lang in LANGS)
    return f'''<!doctype html>
<html lang="{t["html_lang"]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="keywords" content="{e(t["keywords"])}">
{robots}
<link rel="canonical" href="{BASE}{canon}">
{hreflangs}
<link rel="alternate" hreflang="x-default" href="{BASE}{alt_paths["es"]}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Kimu Txalaparta">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{BASE}{canon}">
<meta property="og:image" content="{og_img}">
<meta property="og:locale" content="{LANG_LOCALE[t["html_lang"]]}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#D8D4CD">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preload" href="/fonts/inter-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/fonts/ibm-plex-mono-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/kimu.css">
<script>document.documentElement.className+=" js"</script>
{extra}
</head>'''

def topbar(t, prefix, paths, home):
    return f'''<a class="skip" href="#main">{t["skip"]}</a>
<header class="top">
<a class="wordmark" href="{home}" aria-label="Kimu Txalaparta">KIMU<span class="u" aria-hidden="true"></span><small aria-hidden="true">TXALAPARTA</small></a>
<div class="bar">
<a class="brand-mini" href="{home}">KIMU_TXALAPARTA</a>
{nav(t, prefix)}
{lang_nav(t, paths)}
{social(t)}
<button class="plus" id="plus" type="button" aria-expanded="false" aria-controls="panel" aria-label="{t["menu_open"]}" data-open="{t["menu_open"]}" data-close="{t["menu_close"]}"></button>
</div>
<div class="panel" id="panel">{nav(t, prefix)}{lang_nav(t, paths)}{social(t)}</div>
</header>'''

def footer(t):
    home = t["path"]
    return f'''<footer class="foot">
<div class="c1"><p><strong>Kimu Txalaparta</strong></p><p>Donostia · Euskal Herria</p>{social(t)}</div>
<div class="c2"><p>{t["foot_mgmt"]}</p><p><a href="{MUSUBI}" target="_blank" rel="noopener">Musubigara®</a></p><p><a href="{MUSUBI}" target="_blank" rel="noopener">{e(t["foot_mgmt_desc"])}</a></p><p><a href="mailto:{EMAIL}">{EMAIL}</a></p></div>
<div class="c3"><ul><li><a href="{t["legal_path"]}">{t["legal"]}</a></li><li><a href="{t["privacy_path"]}">{t["privacy"]}</a></li></ul><p style="margin-top:12px">© 2026 Kimu Txalaparta</p></div>
<div class="big" aria-hidden="true">KIMU_</div>
</footer>
<a class="cta-float" href="{e(wa(t))}" target="_blank" rel="noopener" aria-label="{t["cta_float"]} — WhatsApp ({t["newtab"]})">{t["cta_float"]} {ICON["arrow"]}</a>
<script src="/assets/kimu.js" defer></script>
</body>
</html>'''

def jsonld(t):
    data = {
      "@context": "https://schema.org",
      "@type": "MusicGroup",
      "name": "Kimu Txalaparta",
      "alternateName": "KIMU Txalaparta",
      "url": BASE + t["path"],
      "image": BASE + "/img/og.jpg",
      "description": t["desc"],
      "keywords": t["keywords"],
      "genre": ["Txalaparta", "Música tradicional vasca", "Percusión"],
      "foundingDate": "2012",
      "foundingLocation": {"@type": "Place", "name": "Donostia / San Sebastián"},
      "inLanguage": t["html_lang"],
      "sameAs": [YT, IG, FB],
      "album": {"@type": "MusicAlbum", "name": "Kimu", "datePublished": "2016-09"},
      "contactPoint": {"@type": "ContactPoint", "contactType": "booking", "email": EMAIL, "telephone": "+" + WA_NUM, "availableLanguage": ["eu", "es", "en", "fr"]},
      "parentOrganization": {"@type": "Organization", "name": "Musubigara", "url": MUSUBI, "description": "Gestión cultural y contratación artística."},
    }
    return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False) + "</script>"

def jsonld_inmersion(lang):
    t = T[lang]
    m = INMERSION[lang]
    path = INMERSION_PATH[lang]
    data = {
      "@context": "https://schema.org",
      "@graph": [
        {
          "@type": "Service",
          "name": m["h1"],
          "serviceType": m["kicker"],
          "description": m["desc"],
          "url": BASE + path,
          "inLanguage": t["html_lang"],
          "areaServed": {"@type": "Place", "name": "Euskadi"},
          "provider": {"@type": "MusicGroup", "name": "Kimu Txalaparta", "url": BASE + t["path"]},
          "audience": {"@type": "Audience", "audienceType": ", ".join(a.rstrip(".") for a in m["audience"])},
          "offers": {"@type": "Offer", "url": BASE + path, "availability": "https://schema.org/InStock"},
        },
        {
          "@type": "BreadcrumbList",
          "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Kimu Txalaparta", "item": BASE + t["path"]},
            {"@type": "ListItem", "position": 2, "name": t["nav_imm"], "item": BASE + path},
          ],
        },
      ],
    }
    return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False) + "</script>"

def home(lang):
    t = T[lang]
    home_paths = {l: T[l]["path"] for l in LANGS}
    f = t["f"]
    out = [head(t, t["title"], t["desc"], t["path"], home_paths, jsonld(t)), "<body>", topbar(t, "", home_paths, t["path"]), '<main id="main">']
    # Portada
    out.append(f'''<section class="hero" aria-label="Kimu Txalaparta">
<h1 class="vh">{e(t.get("h1", "Kimu Txalaparta"))}</h1>
<div class="hero-fold">
<div class="grid hero-land">
<p class="box hero-box reveal">{t["hero_box"]}</p>
<div class="hero-side reveal" style="--d:.12s">{"".join(f"<p>{e(p).replace('Musubigara®','<a href=\"'+MUSUBI+'\" target=\"_blank\" rel=\"noopener\">Musubigara®</a>')}</p>" for p in t["hero_side"])}</div>
<div class="hero-ctas reveal" style="--d:.24s"><a class="btn" href="#contacto">{t["cta_hire"]} {ICON["arrow"]}</a><a class="btn ghost" href="#multimedia">{t["cta_watch"]}</a></div>
</div>
<div class="ticker" aria-hidden="true"><span>{(e(t["ticker"])*6)}</span></div>
</div>
<div class="grid hero-photo">
<figure class="hero-img reveal"><img src="/img/kimu-sergio-nagore-hero-l.webp" width="1280" height="720" alt="{e(t["hero_alt"])}" fetchpriority="high"><figcaption>{e(t["hero_cap"])}</figcaption></figure>
</div></section>''')
    # 01
    feat_idx = 2  # posición (1-indexada) de la oferta destacada: Inmersión cultural
    feat_h, feat_p = t["offers"][feat_idx-1]
    feat_h_mq = (f"_{e(feat_h)}" * 6) + "_"
    feat_p_mq = (f"_{e(feat_p)}" * 4) + "_"
    offer_feat = f'''<div class="offer-feat reveal">
<div class="offer-feat-ticker" aria-hidden="true"><span>{(e(t["imm_ticker"])*6)}</span></div>
<span class="feat-badge">{ICON["wave"]} {e(t["offer_featured"])}</span>
<h3 class="vh">{e(feat_h)}</h3>
<div class="offer-feat-line offer-feat-line--h" aria-hidden="true"><span>{feat_h_mq}</span></div>
<p class="vh">{e(feat_p)}</p>
<div class="offer-feat-line offer-feat-line--p" aria-hidden="true"><span>{feat_p_mq}</span></div>
<a class="btn" href="{INMERSION_PATH[lang]}">{e(INMERSION[lang]["more"])} {ICON["arrow"]}</a>
</div>'''
    offer_parts = []
    for n,(i,(h,p)) in enumerate(((i,o) for i,o in enumerate(t["offers"],1) if i != feat_idx), 1):
        if i == 1:
            cls = "card reveal card-highlight"
            show_tag = f'<p class="show-tag">{e(t["offer_show_label"])}: «{SHOW_NAME}»</p>'
            desc_html = "".join(f"<p>{e(d)}</p>" for d in t["offer_show_desc"])
        else:
            cls, show_tag, desc_html = "card reveal", "", f"<p>{e(p)}</p>"
        offer_parts.append(f'<article class="{cls}" style="--d:{.05*n}s"><span class="n">[0{n}]</span><h3>{e(h)}</h3>{show_tag}{desc_html}</article>')
    offers = "".join(offer_parts)
    why = "".join(f"<li>{e(w).replace('Musubigara®','<a href=\"'+MUSUBI+'\" target=\"_blank\" rel=\"noopener\">Musubigara®</a>')}</li>" for w in t["why"])
    out.append(f'''<details class="sec acc" id="kimu" open>
<summary><h2 class="sec-h" id="kimu-t"><span class="idx">[01]</span>{t["kimu_h"]}</h2></summary>
<div class="acc-body">
<div class="intro"><p class="box">{e(t["kimu_box"])}</p><p class="who">{e(t["kimu_who"])}</p></div>
<p class="kicker" style="margin-top:56px">{t["offers_k"]}</p>
{offer_feat}
<div class="offers">{offers}</div>
<div class="why"><h3>{t["why_h"]}</h3><ul>{why}</ul></div>
</div></details>''')
    # 02
    facts = "".join(f"<div><strong>{a}</strong><span>{e(b)}</span></div>" for a,b in t["facts"])
    out.append(f'''<details class="sec acc" id="biografia" open>
<summary><h2 class="sec-h" id="bio-t"><span class="idx">[02]</span>{t["bio_h"]}</h2></summary>
<div class="acc-body">
<div class="bio"><figure><img src="/img/v-54pJoDG15Io-l.webp" width="1280" height="720" alt="{e(t["bio_alt"])}" loading="lazy"></figure>
<div class="txt">{"".join(f"<p>{p}</p>" for p in t["bio"])}</div>
<div class="facts">{facts}</div></div>
</div></details>''')
    # 03
    spec = "".join(f"<div><dt>{e(a)}</dt><dd>{b}</dd></div>" for a,b in t["spec"])
    instr = "".join(f'<article><img src="/img/{img}.webp" width="960" height="540" alt="{e(alt)}" loading="lazy"><div class="in"><h3>{e(h)}</h3><p>{e(p)}</p></div></article>' for img,h,p,alt in t["instr"])
    rider_pdf = f"/descargas/kimu-txalaparta-rider-{lang}.pdf"
    out.append(f'''<details class="sec acc" id="propuesta" open>
<summary><h2 class="sec-h" id="prop-t"><span class="idx">[03]</span>{t["prop_h"]}</h2></summary>
<div class="acc-body">
<dl class="spec">{spec}</dl>
<div class="instr">{instr}</div>
<div class="rider"><div class="box"><h3>{t["rider_h"]}</h3>{"".join(f"<p>{r}</p>" for r in t["rider"])}</div>
<div class="dl"><a class="btn" href="{rider_pdf}" download>{ICON["dl"]} {t["rider_dl"]}</a><p>{e(t["rider_note"])}</p></div></div>
</div></details>''')
    # 04
    vids = "".join(
        f'<figure class="video{" big" if big else ""}"><button class="play" type="button" data-yt="{vid}" data-title="{e(title)}" aria-label="{t["play"]}: {e(title)}">'
        f'<img src="/img/v-{vid}{"-l" if big else ""}.webp" alt="" loading="lazy" width="960" height="540"></button><figcaption>{e(title)}</figcaption></figure>'
        for vid,title,big in VIDEOS) + f'<a class="video more" href="{YT}" target="_blank" rel="noopener"><span>{t["videos_more"]} ↗</span></a>'
    photos = "".join(f'<a href="/img/{p}-l.webp" target="_blank" rel="noopener"><img src="/img/{p}.webp" alt="{e(t["photo_alt"])}" loading="lazy" width="960" height="540"></a>' for p in PHOTOS)
    out.append(f'''<details class="sec acc" id="multimedia" open>
<summary><h2 class="sec-h" id="mm-t"><span class="idx">[04]</span>{t["mm_h"]}</h2></summary>
<div class="acc-body">
<div class="sub" style="margin-top:0"><h3>_{t["videos_h"]}</h3><a href="{YT}" target="_blank" rel="noopener">{t["videos_more"]} ↗</a></div>
<div class="videos">{vids}</div>
<p class="yt-note">{e(t["yt_note"])}</p>
<div class="sub"><h3>_{t["listen_h"]}</h3></div>
<div class="listen"><div class="box"><p>{e(t["listen_txt"])}</p><a class="btn" href="{SPOTIFY}" target="_blank" rel="noopener">{ICON["sp"]} {t["listen_btn"]}</a></div></div>
<div class="sub"><h3>_{t["photos_h"]}</h3></div>
<div class="photos">{photos}</div>
<div class="sub"><h3>_{t["ig_h"]}</h3><a href="{IG}" target="_blank" rel="noopener">@kimutxalaparta ↗</a></div>
<div class="ig"><a class="handle" href="{IG}" target="_blank" rel="noopener">@kimutxalaparta</a><span>{e(t["ig_txt"])}</span></div>
</div></details>''')
    # 05
    names = ", ".join(n if n.startswith("<em") else f"<span>{e(n)}</span>" for n in t["col_names"])
    out.append(f'''<details class="sec acc" id="colaboraciones" open>
<summary><h2 class="sec-h" id="col-t"><span class="idx">[05]</span>{t["col_h"]}</h2></summary>
<div class="acc-body">
<div class="collab"><p class="lead">{e(t["col_lead"])}</p><p class="names">{names}{t["col_end"]}</p><p class="who" style="margin-top:14px">{e(t["col_note"]).replace('Musubigara®', MUSUBI_LINK)}</p></div>
</div></details>''')
    # 06
    opts = "".join(f"<option>{e(o)}</option>" for o in f["types"])
    out.append(f'''<details class="sec acc" id="contacto" open>
<summary><h2 class="sec-h" id="con-t"><span class="idx">[06]</span>{t["con_h"]}</h2></summary>
<div class="acc-body">
<div class="contact">
<div class="direct"><p class="box">{e(t["con_box"])}</p>
<p class="kicker">{t["con_mgmt"]} · <a href="{MUSUBI}" target="_blank" rel="noopener">Musubigara®</a></p>
<a class="big" href="mailto:{EMAIL}?subject=Kimu%20Txalaparta">{EMAIL}</a>
<a class="btn ghost" href="{e(wa(t))}" target="_blank" rel="noopener">{ICON["wa"]} {t["con_wa"]}</a></div>
<form class="f" name="contratacion" method="POST" action="{t["thanks_path"]}" data-netlify="true" netlify-honeypot="bot-field">
<input type="hidden" name="form-name" value="contratacion"><input type="hidden" name="idioma" value="{lang}">
<p class="hp"><label>No rellenar <input name="bot-field"></label></p>
<div><label for="f-name-{lang}">{f["name"]}</label><input id="f-name-{lang}" name="nombre" autocomplete="name" required></div>
<div><label for="f-org-{lang}">{f["org"]}</label><input id="f-org-{lang}" name="entidad" autocomplete="organization"></div>
<div><label for="f-email-{lang}">{f["email"]}</label><input id="f-email-{lang}" name="email" type="email" autocomplete="email" required></div>
<div><label for="f-tel-{lang}">{f["phone"]}</label><input id="f-tel-{lang}" name="telefono" type="tel" autocomplete="tel"></div>
<div><label for="f-type-{lang}">{f["type"]}</label><select id="f-type-{lang}" name="tipo">{opts}</select></div>
<div><label for="f-cap-{lang}">{f["cap"]}</label><input id="f-cap-{lang}" name="aforo" inputmode="numeric"></div>
<div class="full"><label for="f-date-{lang}">{f["date"]}</label><input id="f-date-{lang}" name="fecha_lugar"></div>
<div class="full"><label for="f-msg-{lang}">{f["msg"]}</label><textarea id="f-msg-{lang}" name="mensaje"></textarea></div>
<div class="full"><label class="chk"><input type="checkbox" name="consentimiento" value="si" required><span>{f["consent"]}</span></label></div>
<div class="full"><button class="btn" type="submit">{f["send"]} {ICON["arrow"]}</button></div>
</form></div>
</div></details>''')
    out.append("</main>")
    out.append(footer(t))
    return "\n".join(out)

# ── Páginas legales ──────────────────────────────────────────────
TITULAR_ES = (f"<p><strong>Titular:</strong> Ignacio Sanz Arana ({MUSUBI_LINK}, gestión cultural), responsable de la gestión y contratación de Kimu Txalaparta.<br>"
              "<strong>NIF:</strong> 72752567W<br><strong>Domicilio:</strong> Pintor Pablo Uranga 12, 01008 Vitoria-Gasteiz (Álava), España.<br>"
              f"<strong>Correo electrónico:</strong> <a href=\"mailto:{EMAIL}\">{EMAIL}</a></p>")
TITULAR_EU = (f"<p><strong>Titularra:</strong> Ignacio Sanz Arana ({MUSUBI_LINK}, kultur kudeaketa), Kimu Txalapartaren kudeaketaren eta kontratazioaren arduraduna.<br>"
              "<strong>IFZ:</strong> 72752567W<br><strong>Helbidea:</strong> Pintor Pablo Uranga 12, 01008 Vitoria-Gasteiz (Araba), Espainia.<br>"
              f"<strong>Helbide elektronikoa:</strong> <a href=\"mailto:{EMAIL}\">{EMAIL}</a></p>")
TITULAR_EN = (f"<p><strong>Owner:</strong> Ignacio Sanz Arana ({MUSUBI_LINK}, cultural management), responsible for the management and booking of Kimu Txalaparta.<br>"
              "<strong>Tax ID (NIF):</strong> 72752567W<br><strong>Address:</strong> Pintor Pablo Uranga 12, 01008 Vitoria-Gasteiz (Álava), Spain.<br>"
              f"<strong>Email:</strong> <a href=\"mailto:{EMAIL}\">{EMAIL}</a></p>")
TITULAR_FR = (f"<p><strong>Titulaire :</strong> Ignacio Sanz Arana ({MUSUBI_LINK}, gestion culturelle), responsable de la gestion et du booking de Kimu Txalaparta.<br>"
              "<strong>NIF :</strong> 72752567W<br><strong>Adresse :</strong> Pintor Pablo Uranga 12, 01008 Vitoria-Gasteiz (Álava), Espagne.<br>"
              f"<strong>E-mail :</strong> <a href=\"mailto:{EMAIL}\">{EMAIL}</a></p>")

LEGAL = {
 ("es","legal"): ("Aviso legal", f'''<p>Última actualización: 16 de noviembre de 2026</p>
<h2>1. Datos identificativos</h2><p>En cumplimiento del artículo 10 de la Ley 34/2002, de Servicios de la Sociedad de la Información y de Comercio Electrónico (LSSI-CE), se informa de que este sitio web es titularidad de:</p>{TITULAR_ES}
<h2>2. Objeto y condiciones de uso</h2><p>Esta web presenta el proyecto musical Kimu Txalaparta y permite solicitar información para su contratación. El acceso y uso de la web atribuyen la condición de usuario e implican la aceptación de este aviso legal. El usuario se compromete a hacer un uso adecuado de los contenidos, conforme a la ley, la buena fe y el orden público.</p>
<h2>3. Propiedad intelectual e industrial</h2><p>Los textos, fotografías, vídeos, diseño y demás contenidos de esta web pertenecen a Kimu Txalaparta, a {MUSUBI_LINK} o a sus respectivos autores, y se utilizan con la debida autorización. Queda prohibida su reproducción, distribución, comunicación pública o transformación sin autorización expresa y por escrito.</p>
<h2>4. Responsabilidad</h2><p>Se hace lo posible por que la información sea exacta y esté actualizada, pero no se garantiza la ausencia de errores ni la disponibilidad continua del sitio. La web contiene enlaces a sitios de terceros (YouTube, Instagram, Spotify, Facebook, WhatsApp) sobre cuyo contenido no se tiene control ni se asume responsabilidad.</p>
<h2>5. Protección de datos y cookies</h2><p>El tratamiento de datos personales se rige por la <a href="/privacidad/">política de privacidad</a>. Esta web no instala cookies propias ni de análisis.</p>
<h2>6. Legislación aplicable y jurisdicción</h2><p>Este aviso legal se rige por la legislación española. Para cualquier controversia, las partes se someten a los juzgados y tribunales de Vitoria-Gasteiz, salvo que la normativa de consumidores y usuarios establezca otro fuero imperativo.</p>'''),
 ("es","privacy"): ("Política de privacidad", f'''<p>Última actualización: 16 de noviembre de 2026</p>
<h2>1. Responsable del tratamiento</h2>{TITULAR_ES}
<h2>2. Qué datos tratamos y para qué</h2><p><strong>Formulario de contratación.</strong> Nombre y apellidos, entidad, correo electrónico, teléfono (opcional), tipo de actuación, fecha y lugar previstos, aforo, mensaje e idioma de la página. La finalidad es atender tu solicitud y enviarte una propuesta.</p><p><strong>Correo electrónico o WhatsApp.</strong> Nombre, dirección o teléfono y el contenido de tu mensaje, para responder a tu consulta.</p><p>No elaboramos perfiles ni tomamos decisiones automatizadas, y no te suscribimos a ningún boletín.</p>
<h2>3. Base jurídica</h2><p>Tu consentimiento (art. 6.1.a RGPD), que prestas al marcar la casilla del formulario o al escribirnos, y la aplicación de medidas precontractuales a petición tuya (art. 6.1.b RGPD). Puedes retirar el consentimiento en cualquier momento.</p>
<h2>4. Destinatarios y transferencias internacionales</h2><p>No cedemos tus datos a terceros salvo obligación legal. Nos apoyamos en proveedores que actúan como encargados del tratamiento: <strong>Netlify, Inc.</strong> (Estados Unidos), alojamiento de la web y recepción de los formularios; <strong>Google Ireland Limited</strong>, servicio de correo. Si decides escribirnos por WhatsApp o visitar Instagram o Facebook, se aplica la política de <strong>Meta Platforms Ireland Ltd.</strong>; si reproduces un vídeo, la de <strong>Google (YouTube)</strong>. Las transferencias a Estados Unidos se amparan en las cláusulas contractuales tipo de la Comisión Europea o en el Marco de Privacidad de Datos UE-EE. UU.</p>
<h2>5. Vídeos de YouTube y cookies</h2><p>Esta web no usa cookies propias ni herramientas de análisis. Los vídeos se muestran como imagen y el reproductor de YouTube (dominio youtube-nocookie.com) solo se carga cuando pulsas «play»; a partir de ese momento, YouTube puede tratar datos según su propia política.</p>
<h2>6. Plazo de conservación</h2><p>Mientras se gestiona tu solicitud y, después, bloqueados durante los plazos de prescripción legal.</p>
<h2>7. Tus derechos</h2><p>Puedes ejercer los derechos de acceso, rectificación, supresión, oposición, limitación y portabilidad escribiendo a <a href="mailto:{EMAIL}">{EMAIL}</a>. Si consideras que no se han respetado, puedes reclamar ante la Agencia Española de Protección de Datos (www.aepd.es).</p>'''),
 ("eu","legal"): ("Lege-oharra", f'''<p>Azken eguneratzea: 2026ko azaroaren 16a</p>
<h2>1. Datu identifikatzaileak</h2><p>Informazioaren Gizartearen Zerbitzuen eta Merkataritza Elektronikoaren 34/2002 Legearen (LSSI-CE) 10. artikulua betez, jakinarazten da webgune honen titularra hau dela:</p>{TITULAR_EU}
<h2>2. Xedea eta erabilera-baldintzak</h2><p>Webgune honek Kimu Txalaparta musika-proiektua aurkezten du eta hura kontratatzeko informazioa eskatzeko aukera ematen du. Webgunera sartzeak eta hura erabiltzeak erabiltzaile izaera ematen du eta lege-ohar hau onartzea dakar.</p>
<h2>3. Jabetza intelektuala eta industriala</h2><p>Webgune honetako testuak, argazkiak, bideoak, diseinua eta gainerako edukiak Kimu Txalapartarenak, {MUSUBI_LINK}-renak edo dagozkien egileenak dira, eta behar bezalako baimenarekin erabiltzen dira. Debekatuta dago horiek erreproduzitzea, banatzea, jendaurrean komunikatzea edo eraldatzea, berariazko baimen idatzirik gabe.</p>
<h2>4. Erantzukizuna</h2><p>Ahalegina egiten da informazioa zehatza eta eguneratua izan dadin, baina ez da bermatzen akatsik ez dagoenik edo webgunea etengabe erabilgarri dagoenik. Webguneak hirugarrenen guneetarako estekak ditu (YouTube, Instagram, Spotify, Facebook, WhatsApp), eta horien edukiaren gaineko erantzukizunik ez da hartzen.</p>
<h2>5. Datuen babesa eta cookieak</h2><p>Datu pertsonalen tratamendua <a href="/eu/pribatutasun-politika/">pribatutasun-politikak</a> arautzen du. Webgune honek ez du cookie propiorik ez analitikorik instalatzen.</p>
<h2>6. Legeria aplikagarria eta jurisdikzioa</h2><p>Lege-ohar hau Espainiako legeriak arautzen du. Edozein gatazkatarako, aldeak Vitoria-Gasteizko epaitegi eta auzitegien mende jartzen dira, kontsumitzaileen araudiak beste foru derrigorrezko bat ezartzen ez badu.</p>'''),
 ("eu","privacy"): ("Pribatutasun-politika", f'''<p>Azken eguneratzea: 2026ko azaroaren 16a</p>
<h2>1. Tratamenduaren arduraduna</h2>{TITULAR_EU}
<h2>2. Zer datu tratatzen ditugu eta zertarako</h2><p><strong>Kontratazio-formularioa.</strong> Izen-abizenak, erakundea, helbide elektronikoa, telefonoa (aukerakoa), emanaldi mota, aurreikusitako data eta lekua, edukiera, mezua eta orriaren hizkuntza. Helburua zure eskaerari erantzutea eta proposamen bat bidaltzea da.</p><p><strong>Posta elektronikoa edo WhatsApp.</strong> Izena, helbidea edo telefonoa eta zure mezuaren edukia, zure kontsultari erantzuteko.</p><p>Ez dugu profilik egiten ez erabaki automatizaturik hartzen, eta ez zaitugu inolako buletinetara harpidetzen.</p>
<h2>3. Oinarri juridikoa</h2><p>Zure baimena (DBEO 6.1.a art.), formularioko laukia markatzean edo guri idaztean ematen duzuna, eta zuk eskatuta kontratu aurreko neurriak aplikatzea (DBEO 6.1.b art.). Baimena edozein unetan erretira dezakezu.</p>
<h2>4. Hartzaileak eta nazioarteko transferentziak</h2><p>Ez diegu zure datuak hirugarrenei lagatzen, legezko betebeharrik ez badago. Tratamendu-eragile gisa jarduten duten hornitzaileez baliatzen gara: <strong>Netlify, Inc.</strong> (Ameriketako Estatu Batuak), webgunearen ostatua eta formularioen jasoera; <strong>Google Ireland Limited</strong>, posta-zerbitzua. WhatsAppez idaztea edo Instagram edo Facebook bisitatzea erabakitzen baduzu, <strong>Meta Platforms Ireland Ltd.</strong>-en politika aplikatzen da; bideo bat erreproduzitzen baduzu, <strong>Googlerena (YouTube)</strong>. AEBetarako transferentziak Europako Batzordearen kontratu-klausula tipoetan edo EB-AEB Datuen Pribatutasun Esparruan oinarritzen dira.</p>
<h2>5. YouTube bideoak eta cookieak</h2><p>Webgune honek ez du cookie propiorik ez analisi-tresnarik erabiltzen. Bideoak irudi gisa erakusten dira, eta YouTuberen erreproduzigailua (youtube-nocookie.com domeinua) «play» sakatzen duzunean bakarrik kargatzen da; une horretatik aurrera, YouTubek bere politikaren arabera trata ditzake datuak.</p>
<h2>6. Kontserbazio-epea</h2><p>Zure eskaera kudeatzen den bitartean eta, ondoren, blokeatuta, legezko preskripzio-epeetan.</p>
<h2>7. Zure eskubideak</h2><p>Sarbide, zuzenketa, ezabaketa, aurkaratze, mugatze eta eramangarritasun eskubideak erabil ditzakezu <a href="mailto:{EMAIL}">{EMAIL}</a> helbidera idatziz. Errespetatu ez direla uste baduzu, Datuak Babesteko Espainiako Bulegoan (www.aepd.es) erreklama dezakezu.</p>'''),
 ("en","legal"): ("Legal notice", f'''<p>Last updated: 16 November 2026</p>
<h2>1. Identifying information</h2><p>In compliance with article 10 of Spanish Law 34/2002 on Information Society Services and Electronic Commerce (LSSI-CE), you are informed that this website belongs to:</p>{TITULAR_EN}
<h2>2. Purpose and terms of use</h2><p>This website presents the Kimu Txalaparta music project and allows visitors to request information in order to book it. Accessing and using the website grants the status of user and implies acceptance of this legal notice. Users agree to make appropriate use of the content, in accordance with the law, good faith and public order.</p>
<h2>3. Intellectual and industrial property</h2><p>The texts, photographs, videos, design and other content of this website belong to Kimu Txalaparta, to {MUSUBI_LINK} or to their respective authors, and are used with due authorisation. Their reproduction, distribution, public communication or transformation without express written authorisation is prohibited.</p>
<h2>4. Liability</h2><p>Every effort is made to keep the information accurate and up to date, but neither the absence of errors nor the continuous availability of the site can be guaranteed. The website contains links to third-party sites (YouTube, Instagram, Spotify, Facebook, WhatsApp) whose content is not controlled and for which no responsibility is assumed.</p>
<h2>5. Data protection and cookies</h2><p>The processing of personal data is governed by the <a href="/en/privacy-policy/">privacy policy</a>. This website does not install its own or analytics cookies.</p>
<h2>6. Applicable law and jurisdiction</h2><p>This legal notice is governed by Spanish law. For any dispute, the parties submit to the courts of Vitoria-Gasteiz, unless consumer-protection regulations establish another mandatory venue.</p>'''),
 ("en","privacy"): ("Privacy policy", f'''<p>Last updated: 16 November 2026</p>
<h2>1. Data controller</h2>{TITULAR_EN}
<h2>2. What data we process and why</h2><p><strong>Booking form.</strong> Full name, organisation, email address, phone number (optional), type of performance, expected date and place, audience size, message and the language of the page. The purpose is to handle your request and send you a proposal.</p><p><strong>Email or WhatsApp.</strong> Name, address or phone number and the content of your message, in order to respond to your enquiry.</p><p>We do not build profiles or make automated decisions, and we do not subscribe you to any newsletter.</p>
<h2>3. Legal basis</h2><p>Your consent (art. 6.1.a GDPR), given by ticking the form checkbox or by writing to us, and the application of pre-contractual measures at your request (art. 6.1.b GDPR). You may withdraw your consent at any time.</p>
<h2>4. Recipients and international transfers</h2><p>We do not share your data with third parties except where legally required. We rely on providers acting as data processors: <strong>Netlify, Inc.</strong> (United States), hosting of the website and receipt of the forms; <strong>Google Ireland Limited</strong>, email service. If you choose to write to us on WhatsApp or visit Instagram or Facebook, the policy of <strong>Meta Platforms Ireland Ltd.</strong> applies; if you play a video, that of <strong>Google (YouTube)</strong> applies. Transfers to the United States are covered by the European Commission's standard contractual clauses or by the EU-US Data Privacy Framework.</p>
<h2>5. YouTube videos and cookies</h2><p>This website does not use its own cookies or analytics tools. Videos are shown as an image, and the YouTube player (youtube-nocookie.com domain) only loads once you press «play»; from that moment on, YouTube may process data according to its own policy.</p>
<h2>6. Retention period</h2><p>While your request is being handled and, afterwards, blocked for the legally applicable limitation periods.</p>
<h2>7. Your rights</h2><p>You may exercise your rights of access, rectification, erasure, objection, restriction and portability by writing to <a href="mailto:{EMAIL}">{EMAIL}</a>. If you believe your rights have not been respected, you may lodge a complaint with the Spanish Data Protection Agency (www.aepd.es).</p>'''),
 ("fr","legal"): ("Mentions légales", f'''<p>Dernière mise à jour : 16 novembre 2026</p>
<h2>1. Données d'identification</h2><p>Conformément à l'article 10 de la loi espagnole 34/2002 sur les services de la société de l'information et le commerce électronique (LSSI-CE), il est porté à votre connaissance que ce site web appartient à :</p>{TITULAR_FR}
<h2>2. Objet et conditions d'utilisation</h2><p>Ce site présente le projet musical Kimu Txalaparta et permet de demander des informations en vue de son booking. L'accès et l'utilisation du site confèrent la qualité d'utilisateur et impliquent l'acceptation des présentes mentions légales. L'utilisateur s'engage à faire un usage approprié des contenus, conformément à la loi, à la bonne foi et à l'ordre public.</p>
<h2>3. Propriété intellectuelle et industrielle</h2><p>Les textes, photographies, vidéos, le design et les autres contenus de ce site appartiennent à Kimu Txalaparta, à {MUSUBI_LINK} ou à leurs auteurs respectifs, et sont utilisés avec l'autorisation requise. Leur reproduction, distribution, communication publique ou transformation sans autorisation expresse et écrite est interdite.</p>
<h2>4. Responsabilité</h2><p>Tout est mis en œuvre pour que les informations soient exactes et à jour, sans toutefois garantir l'absence d'erreurs ni la disponibilité continue du site. Le site contient des liens vers des sites tiers (YouTube, Instagram, Spotify, Facebook, WhatsApp) dont le contenu n'est ni contrôlé ni garanti.</p>
<h2>5. Protection des données et cookies</h2><p>Le traitement des données personnelles est régi par la <a href="/fr/politique-de-confidentialite/">politique de confidentialité</a>. Ce site n'installe pas de cookies propres ni d'analyse.</p>
<h2>6. Droit applicable et juridiction</h2><p>Les présentes mentions légales sont régies par le droit espagnol. Pour tout litige, les parties se soumettent aux tribunaux de Vitoria-Gasteiz, sauf si la réglementation relative aux consommateurs établit un autre for impératif.</p>'''),
 ("fr","privacy"): ("Politique de confidentialité", f'''<p>Dernière mise à jour : 16 novembre 2026</p>
<h2>1. Responsable du traitement</h2>{TITULAR_FR}
<h2>2. Quelles données nous traitons et pourquoi</h2><p><strong>Formulaire de booking.</strong> Nom et prénom, structure, adresse e-mail, téléphone (facultatif), type de prestation, date et lieu prévus, jauge, message et langue de la page. La finalité est de traiter votre demande et de vous envoyer une proposition.</p><p><strong>E-mail ou WhatsApp.</strong> Nom, adresse ou téléphone et le contenu de votre message, afin de répondre à votre demande.</p><p>Nous n'établissons pas de profils et ne prenons pas de décisions automatisées, et nous ne vous inscrivons à aucune newsletter.</p>
<h2>3. Base juridique</h2><p>Votre consentement (art. 6.1.a RGPD), que vous donnez en cochant la case du formulaire ou en nous écrivant, et l'application de mesures précontractuelles à votre demande (art. 6.1.b RGPD). Vous pouvez retirer votre consentement à tout moment.</p>
<h2>4. Destinataires et transferts internationaux</h2><p>Nous ne cédons pas vos données à des tiers, sauf obligation légale. Nous faisons appel à des prestataires agissant en tant que sous-traitants : <strong>Netlify, Inc.</strong> (États-Unis), hébergement du site et réception des formulaires ; <strong>Google Ireland Limited</strong>, service de messagerie. Si vous choisissez de nous écrire sur WhatsApp ou de visiter Instagram ou Facebook, la politique de <strong>Meta Platforms Ireland Ltd.</strong> s'applique ; si vous lisez une vidéo, celle de <strong>Google (YouTube)</strong>. Les transferts vers les États-Unis s'appuient sur les clauses contractuelles types de la Commission européenne ou sur le cadre de protection des données UE-États-Unis.</p>
<h2>5. Vidéos YouTube et cookies</h2><p>Ce site n'utilise pas de cookies propres ni d'outils d'analyse. Les vidéos sont affichées sous forme d'image et le lecteur YouTube (domaine youtube-nocookie.com) ne se charge que lorsque vous appuyez sur « lecture » ; à partir de ce moment, YouTube peut traiter des données selon sa propre politique.</p>
<h2>6. Durée de conservation</h2><p>Pendant le traitement de votre demande puis, ensuite, en l'état bloqué pendant les délais légaux de prescription.</p>
<h2>7. Vos droits</h2><p>Vous pouvez exercer vos droits d'accès, de rectification, d'effacement, d'opposition, de limitation et de portabilité en écrivant à <a href="mailto:{EMAIL}">{EMAIL}</a>. Si vous estimez qu'ils n'ont pas été respectés, vous pouvez déposer une réclamation auprès de l'Agence espagnole de protection des données (www.aepd.es).</p>'''),
}

# ── Inmersión Cultural (pestaña propia) ──────────────────────────
INMERSION_PATH = {
 "es": "/inmersion-kultural-txalaparta-euskadi/",
 "eu": "/eu/murgiltze-kulturala-txalaparta-euskadin/",
 "en": "/en/cultural-immersion-txalaparta-basque-country/",
 "fr": "/fr/immersion-culturelle-txalaparta-pays-basque/",
}

INMERSION = {
 "es": {
  "title": "Inmersión Txalaparta en Euskadi | Kimu Txalaparta",
  "desc": "Inmersión cultural con txalaparta en Euskadi: concierto inmersivo y cata de producto local en sagardotegis, txokos y enclaves vascos.",
  "more": "Descubre la experiencia",
  "kicker": "Turismo experiencial y sostenible",
  "h1": "Inmersión Cultural con Kimu Txalaparta: música ancestral y gastronomía vasca en una experiencia única",
  "lead": "Kimu Txalaparta propone una experiencia de inmersión cultural en Euskadi que une dos de los grandes patrimonios del País Vasco: la txalaparta, uno de sus instrumentos de percusión más antiguos y singulares, y una gastronomía reconocida internacionalmente. En un único formato, el visitante asiste a un concierto inmersivo en directo y participa en una cata de producto local, en enclaves emblemáticos de la geografía vasca.",
  "facts": [("45-60′","Duración"),("2","Instrumentos: madera y piedra"),("100%","Formato acústico"),("3","Bebidas del territorio")],
  "s1_h": "Una experiencia, dos patrimonios",
  "s1_p": "La Inmersión Cultural recorre el espectacular desarrollo de la txalaparta, uno de los instrumentos más emblemáticos para la difusión de la cultura y la música vasca: desde sus formas tradicionales, mantenidas por las familias que conservaron viva esta tradición desde principios de los años 60, hasta las complejas composiciones contemporáneas de Kimu Txalaparta. Con la madera y la piedra como fuente sonora, el público vive de cerca potentes ritmos, armonías y melodías que lo transportan a un auténtico mundo sonoro. Es una propuesta de turismo experiencial y sostenible —de entre 45 y 60 minutos, formato 100 % acústico y aforo reducido— con un fuerte vínculo histórico con la cultura del caserío y de la sidra/vino. La actuación se completa con una cata de bebida autóctona, uniendo en una misma experiencia dos grandes patrimonios vascos: la tradición musical y la tradición —e innovación— culinaria.",
  "venues_h": "Escenarios emblemáticos de Euskadi",
  "venues_lead": "La experiencia se celebra en lugares con identidad propia, seleccionados para reforzar la autenticidad del encuentro:",
  "venues": ["Sagardotegis (sidrerías tradicionales)","Restaurantes de cocina tradicional vasca","Txokos (sociedades gastronómicas)","Museos y espacios culturales","Otros enclaves de interés turístico y patrimonial"],
  "pairing_h": "Maridaje con producto de la tierra",
  "pairing_lead": "Durante el concierto, el público disfruta de una cata adaptada al territorio en el que se desarrolla la experiencia:",
  "pairing": [("Sagardoa","sidra natural vasca: emblema de la cultura de la sagardotegi y compañera histórica de la txalaparta."),
              ("Txakoli","en Bizkaia y Gipuzkoa, el vino blanco joven, fresco y atlántico de la costa vasca."),
              ("Vino de Rioja Alavesa","en las experiencias celebradas en Araba, tierra de bodegas y viñedo con tradición centenaria.")],
  "pairing_note": "Así, cada sesión se convierte en un viaje sensorial por el territorio: el sonido de la madera y el sabor del producto local se funden en un mismo relato.",
  "photo_alt": "Sidra sirviéndose en un vaso, cultura de la sagardotegi vasca",
  "photo_cap": "La sagardotegi, cuna de la sidra natural vasca",
  "audience_h": "¿A quién va dirigida?",
  "audience_lead": "La Inmersión Cultural está diseñada para un público que busca experiencias auténticas y de calidad:",
  "audience": ["Turismo nacional e internacional que desea descubrir la cultura vasca más allá de lo convencional.","Visitantes que no conocen la txalaparta y quieren vivir un primer contacto memorable con ella.","Amantes de la gastronomía y del enoturismo interesados en el producto local de calidad.","Agencias de viaje, turoperadores, organizadores de eventos y empresas que buscan actividades diferenciales para grupos e incentivos."],
  "format_h": "Formato de la experiencia",
  "format": [("Duración","45-60 minutos"),("Contenido","Concierto inmersivo de txalaparta en directo y cata de bebida autóctona"),("Ubicación","Espacios emblemáticos de Euskadi: sagardotegis, restaurantes tradicionales, txokos, museos y otros enclaves turísticos"),("Producto de la cata","Sidra, txakoli o vino de Rioja Alavesa, según el territorio")],
  "why_h": "Por qué vivir la Inmersión Cultural",
  "why_p": "Porque condensa en una sola experiencia dos de los grandes referentes que Euskadi ofrece al mundo: su patrimonio musical inmaterial y su cultura gastronómica. Una propuesta auténtica, cercana y diferente, que sitúa al visitante en el corazón de la identidad vasca, refuerza el atractivo turístico del territorio y convierte cada viaje en un recuerdo difícil de olvidar.",
  "cta_p": "¿Quieres incorporar la Inmersión Cultural a tu programa, evento o establecimiento? Ponte en contacto con Kimu Txalaparta y diseñaremos contigo la experiencia.",
  "cta_note": "Esta y otras experiencias turístico-culturales en Euskadi las gestiona Musubigara®, consultoría de gestión cultural y turismo experiencial.",
  "cta_label": "Contratar", "cta_href": "/#contacto",
 },
 "eu": {
  "title": "Murgiltze Kulturala: txalaparta eta dastaketa Euskadin | Kimu Txalaparta",
  "desc": "Zuzeneko txalaparta-kontzertu murgiltzailea, sagardo, txakolin edo Arabako Errioxako ardo dastaketarekin, Euskadiko sagardotegi, txoko eta gune enblematikoetan.",
  "more": "Ezagutu esperientzia",
  "kicker": "Turismo esperientziala",
  "h1": "Murgiltze Kulturala Kimu Txalapartarekin: antzinako musika eta euskal gastronomia esperientzia bakar batean",
  "lead": "Kimu Txalapartak Euskadin murgiltze kulturaleko esperientzia bat proposatzen du, Euskal Herriko bi ondare handi batzen dituena: txalaparta, perkusio-tresnarik zaharren eta berezienetako bat, eta nazioartean aitortutako gastronomia bat. Formatu bakar batean, bisitariak zuzeneko kontzertu murgiltzaile bat ikusten du eta bertako produktu baten dastaketan parte hartzen du, euskal geografiako gune enblematikoetan.",
  "facts": [("45-60′","Iraupena"),("2","Tresnak: zura eta harria"),("%100","Formatu akustikoa"),("3","Bertako edari")],
  "s1_h": "Esperientzia bat, bi ondare",
  "s1_p": "Murgiltze Kulturala 45 eta 60 minutu arteko iraupena duen turismo esperientzialeko proposamen bat da, publikoak txalaparta entzun ez ezik, hurbiletik bizi dezan pentsatua: erritmoa, jotzaileen arteko elkarrizketa eta baserriko zein sagardoaren/ardoaren kulturarekin duen lotura historikoa. Emanaldia bertako edari baten dastaketarekin osatzen da, tradizio musikalaren eta euskal sukaldaritza-tradizioaren —eta berrikuntzaren— artean sinergia berezia sortuz.",
  "venues_h": "Euskadiko gune enblematikoak",
  "venues_lead": "Esperientzia nortasun propioa duten lekuetan egiten da, topaketaren autentikotasuna indartzeko aukeratuak:",
  "venues": ["Sagardotegiak (sagardotegi tradizionalak)","Euskal sukaldaritza tradizionaleko jatetxeak","Txokoak","Museoak eta kultur guneak","Turismo- eta ondare-interesa duten beste gune batzuk"],
  "pairing_h": "Bertako produktuarekin maridaia",
  "pairing_lead": "Kontzertuan zehar, publikoak esperientzia garatzen den lurraldera egokitutako dastaketa bat gozatzen du:",
  "pairing": [("Sagardoa","euskal sagardo naturala: sagardotegiaren kulturaren ikurra eta txalapartaren bidelagun historikoa."),
              ("Txakolina","Bizkaian eta Gipuzkoan, euskal kostaldeko ardo zuri gaztea, freskoa eta atlantikoa."),
              ("Arabako Errioxako ardoa","Araban egindako esperientzietan, upategi eta mahastien mendeetako tradizioa duen lurraldean.")],
  "pairing_note": "Horrela, saio bakoitza lurraldean zeharreko bidaia sentsorial bihurtzen da: zurezko soinua eta bertako produktuaren zaporea narrazio bakar batean batzen dira.",
  "photo_alt": "Sagardoa edalontzi batean isurtzen, euskal sagardotegiaren kultura",
  "photo_cap": "Sagardotegia, euskal sagardo naturalaren jaiolekua",
  "audience_h": "Nori zuzenduta dago?",
  "audience_lead": "Murgiltze Kulturala esperientzia autentiko eta kalitatezkoen bila dabilen publikoarentzat diseinatuta dago:",
  "audience": ["Euskal kultura ohikoa baino harago ezagutu nahi duen barne- eta nazioarteko turismoa.","Txalaparta ezagutzen ez duten eta harekin lehen kontaktu gogoangarri bat bizi nahi duten bisitariak.","Bertako produktu kalitatezkoaren eta enoturismoaren zaleak.","Talde eta pizgarrietarako jarduera bereizgarriak bilatzen dituzten bidaia-agentziak, turoperadoreak, ekitaldi-antolatzaileak eta enpresak."],
  "format_h": "Esperientziaren formatua",
  "format": [("Iraupena","45-60 minutu"),("Edukia","Zuzeneko txalaparta-kontzertu murgiltzailea eta bertako edariaren dastaketa"),("Kokapena","Euskadiko gune enblematikoak: sagardotegiak, jatetxe tradizionalak, txokoak, museoak eta beste turismo-gune batzuk"),("Dastatutako produktua","Sagardoa, txakolina edo Arabako Errioxako ardoa, lurraldearen arabera")],
  "why_h": "Zergatik bizi Murgiltze Kulturala",
  "why_p": "Euskadik munduari eskaintzen dizkion bi erreferente handi esperientzia bakar batean biltzen dituelako: bere ondare musikal immateriala eta bere kultura gastronomikoa. Proposamen autentiko, hurbil eta ezberdina, bisitaria euskal identitatearen bihotzean jartzen duena, lurraldearen erakargarritasun turistikoa indartzen duena eta bidaia bakoitza ahazteko zaila den oroitzapen bihurtzen duena.",
  "cta_p": "Murgiltze Kulturala zure programan, ekitaldian edo establezimenduan txertatu nahi duzu? Jarri harremanetan Kimu Txalapartarekin eta elkarrekin diseinatuko dugu esperientzia.",
  "cta_note": "Esperientzia hau eta Euskadiko beste turismo-kultur esperientzia batzuk Musubigara®-k kudeatzen ditu, kultur kudeaketako eta turismo esperientzialeko aholkularitzak.",
  "cta_label": "Kontratatu", "cta_href": "/eu/#contacto",
 },
 "en": {
  "title": "Txalaparta Cultural Immersion in the Basque Country | Kimu Txalaparta",
  "desc": "Cultural immersion with txalaparta in the Basque Country: an immersive concert and a local-product tasting in cider houses, txokos and Basque landmarks.",
  "more": "Discover the experience",
  "kicker": "Experiential and sustainable tourism",
  "h1": "Cultural Immersion with Kimu Txalaparta: ancestral music and Basque gastronomy in a single experience",
  "lead": "Kimu Txalaparta offers a cultural immersion experience in the Basque Country that brings together two of its great heritages: the txalaparta, one of its oldest and most singular percussion instruments, and an internationally recognised gastronomy. In a single format, visitors attend a live immersive concert and take part in a local-product tasting, at emblematic sites across the Basque landscape.",
  "facts": [("45-60′","Duration"),("2","Instruments: wood and stone"),("100%","Acoustic format"),("3","Local drinks")],
  "s1_h": "One experience, two heritages",
  "s1_p": "Cultural Immersion traces the remarkable evolution of the txalaparta, one of the most emblematic instruments for spreading Basque culture and music: from its traditional forms, kept alive by the families who preserved this tradition since the early 1960s, to the complex contemporary compositions of Kimu Txalaparta. With wood and stone as its sound source, the audience experiences up close the powerful rhythms, harmonies and melodies that carry it into a genuine world of sound. It is an experiential, sustainable tourism proposal —lasting between 45 and 60 minutes, 100% acoustic, with a limited audience— with a strong historical link to the culture of the farmstead and of cider and wine. The performance is rounded off with a tasting of a local drink, bringing together in a single experience two great Basque heritages: the musical tradition and the culinary tradition —and innovation.",
  "venues_h": "Emblematic venues of the Basque Country",
  "venues_lead": "The experience takes place in venues with their own identity, chosen to reinforce the authenticity of the encounter:",
  "venues": ["Sagardotegis (traditional cider houses)","Restaurants serving traditional Basque cuisine","Txokos (gastronomic societies)","Museums and cultural spaces","Other sites of tourist and heritage interest"],
  "pairing_h": "Pairing with local produce",
  "pairing_lead": "During the concert, the audience enjoys a tasting adapted to the territory where the experience takes place:",
  "pairing": [("Sagardoa","natural Basque cider: emblem of the cider-house culture and a historic companion of the txalaparta."),
              ("Txakoli","in Biscay and Gipuzkoa, the young, fresh, Atlantic white wine of the Basque coast."),
              ("Rioja Alavesa wine","in the experiences held in Álava, a land of wineries and vineyards with a centuries-old tradition.")],
  "pairing_note": "In this way, each session becomes a sensory journey through the territory: the sound of the wood and the taste of the local produce merge into a single story.",
  "photo_alt": "Cider being poured into a glass, Basque cider-house culture",
  "photo_cap": "The sagardotegi, cradle of natural Basque cider",
  "audience_h": "Who is it for?",
  "audience_lead": "Cultural Immersion is designed for audiences seeking authentic, high-quality experiences:",
  "audience": ["Domestic and international travellers who want to discover Basque culture beyond the conventional.","Visitors who have never encountered the txalaparta and want a memorable first contact with it.","Lovers of gastronomy and wine tourism interested in quality local produce.","Travel agencies, tour operators, event organisers and companies looking for distinctive activities for groups and incentive trips."],
  "format_h": "Format of the experience",
  "format": [("Duration","45-60 minutes"),("Content","Live immersive txalaparta concert and a local-drink tasting"),("Location","Emblematic Basque venues: cider houses, traditional restaurants, txokos, museums and other tourist sites"),("Tasting product","Cider, txakoli or Rioja Alavesa wine, depending on the territory")],
  "why_h": "Why experience Cultural Immersion",
  "why_p": "Because it brings together, in a single experience, two of the great assets the Basque Country offers the world: its intangible musical heritage and its gastronomic culture. An authentic, close and different proposal that places the visitor at the heart of Basque identity, strengthens the territory's tourist appeal and turns every trip into a memory that is hard to forget.",
  "cta_p": "Want to bring Cultural Immersion to your programme, event or venue? Get in touch with Kimu Txalaparta and we will design the experience together.",
  "cta_note": "This and other cultural-tourism experiences in the Basque Country are managed by Musubigara®, a cultural management and experiential tourism consultancy.",
  "cta_label": "Book us", "cta_href": "/en/#contacto",
 },
 "fr": {
  "title": "Immersion Culturelle Txalaparta au Pays Basque | Kimu Txalaparta",
  "desc": "Immersion culturelle avec la txalaparta au Pays Basque : concert immersif et dégustation de produits locaux dans des cidreries, txokos et lieux emblématiques basques.",
  "more": "Découvrir l'expérience",
  "kicker": "Tourisme expérientiel et durable",
  "h1": "Immersion Culturelle avec Kimu Txalaparta : musique ancestrale et gastronomie basque en une expérience unique",
  "lead": "Kimu Txalaparta propose une expérience d'immersion culturelle au Pays Basque qui réunit deux de ses grands patrimoines : la txalaparta, l'un de ses instruments de percussion les plus anciens et les plus singuliers, et une gastronomie reconnue internationalement. En un seul format, le visiteur assiste à un concert immersif en direct et participe à une dégustation de produit local, dans des lieux emblématiques de la géographie basque.",
  "facts": [("45-60′","Durée"),("2","Instruments : bois et pierre"),("100%","Format acoustique"),("3","Boissons du terroir")],
  "s1_h": "Une expérience, deux patrimoines",
  "s1_p": "L'Immersion Culturelle retrace le parcours remarquable de la txalaparta, l'un des instruments les plus emblématiques de la diffusion de la culture et de la musique basques : de ses formes traditionnelles, maintenues par les familles qui ont préservé cette tradition depuis le début des années 1960, jusqu'aux compositions contemporaines complexes de Kimu Txalaparta. Avec le bois et la pierre comme source sonore, le public vit de près des rythmes, harmonies et mélodies puissants qui le transportent dans un véritable univers sonore. C'est une proposition de tourisme expérientiel et durable —de 45 à 60 minutes, format 100 % acoustique et jauge réduite— avec un lien historique fort avec la culture du caserío et du cidre ou du vin. La prestation se termine par une dégustation de boisson locale, réunissant dans une même expérience deux grands patrimoines basques : la tradition musicale et la tradition —et l'innovation— culinaire.",
  "venues_h": "Lieux emblématiques du Pays Basque",
  "venues_lead": "L'expérience se déroule dans des lieux à l'identité propre, choisis pour renforcer l'authenticité de la rencontre :",
  "venues": ["Sagardotegis (cidreries traditionnelles)","Restaurants de cuisine traditionnelle basque","Txokos (sociétés gastronomiques)","Musées et espaces culturels","Autres lieux d'intérêt touristique et patrimonial"],
  "pairing_h": "Accord avec les produits du terroir",
  "pairing_lead": "Pendant le concert, le public profite d'une dégustation adaptée au territoire où se déroule l'expérience :",
  "pairing": [("Sagardoa","cidre naturel basque : emblème de la culture de la cidrerie et compagnon historique de la txalaparta."),
              ("Txakoli","en Biscaye et au Gipuzkoa, le vin blanc jeune, frais et atlantique de la côte basque."),
              ("Vin de Rioja Alavesa","dans les expériences organisées en Álava, terre de domaines viticoles à la tradition séculaire.")],
  "pairing_note": "Ainsi, chaque séance devient un voyage sensoriel à travers le territoire : le son du bois et la saveur du produit local se fondent dans un même récit.",
  "photo_alt": "Cidre versé dans un verre, culture de la cidrerie basque",
  "photo_cap": "La sagardotegi, berceau du cidre naturel basque",
  "audience_h": "À qui s'adresse-t-elle ?",
  "audience_lead": "L'Immersion Culturelle est conçue pour un public en quête d'expériences authentiques et de qualité :",
  "audience": ["Tourisme national et international souhaitant découvrir la culture basque au-delà du conventionnel.","Visiteurs qui ne connaissent pas la txalaparta et veulent vivre avec elle un premier contact mémorable.","Amateurs de gastronomie et d'œnotourisme intéressés par le produit local de qualité.","Agences de voyages, tour-opérateurs, organisateurs d'événements et entreprises à la recherche d'activités différenciantes pour groupes et voyages de motivation.",],
  "format_h": "Format de l'expérience",
  "format": [("Durée","45-60 minutes"),("Contenu","Concert immersif de txalaparta en direct et dégustation de boisson locale"),("Lieu","Lieux emblématiques du Pays Basque : cidreries, restaurants traditionnels, txokos, musées et autres sites touristiques"),("Produit dégusté","Cidre, txakoli ou vin de Rioja Alavesa, selon le territoire")],
  "why_h": "Pourquoi vivre l'Immersion Culturelle",
  "why_p": "Parce qu'elle condense en une seule expérience deux des grandes références que le Pays Basque offre au monde : son patrimoine musical immatériel et sa culture gastronomique. Une proposition authentique, proche et différente, qui place le visiteur au cœur de l'identité basque, renforce l'attrait touristique du territoire et transforme chaque voyage en un souvenir difficile à oublier.",
  "cta_p": "Vous souhaitez intégrer l'Immersion Culturelle à votre programme, votre événement ou votre établissement ? Contactez Kimu Txalaparta et nous concevrons ensemble l'expérience.",
  "cta_note": "Cette expérience et d'autres expériences touristico-culturelles au Pays Basque sont gérées par Musubigara®, conseil en gestion culturelle et tourisme expérientiel.",
  "cta_label": "Nous engager", "cta_href": "/fr/#contacto",
 },
}

def inmersion_page(lang):
    t = T[lang]
    m = INMERSION[lang]
    imm_paths = {l: INMERSION_PATH[l] for l in LANGS}
    path = INMERSION_PATH[lang]
    home_p = t["path"]

    facts = "".join(f'<div class="reveal" style="--d:{.05*i}s"><strong>{e(a)}</strong><span>{e(b)}</span></div>' for i,(a,b) in enumerate(m["facts"]))
    venues = "".join(f'<article class="card reveal" style="--d:{.06*i}s"><span class="n">[{i+1:02d}]</span>{e(v)}</article>' for i,v in enumerate(m["venues"]))
    pairing_items = "".join(f'<li class="reveal" style="--d:{.07*i}s"><strong>{e(a)}</strong><p>{e(b)}</p></li>' for i,(a,b) in enumerate(m["pairing"]))
    audience = "".join(f'<article class="card reveal" style="--d:{.06*i}s"><span class="n">[{i+1:02d}]</span><p>{e(a)}</p></article>' for i,a in enumerate(m["audience"]))
    fmt = "".join(f'<div class="reveal" style="--d:{.06*i}s"><dt>{e(a)}</dt><dd>{e(b)}</dd></div>' for i,(a,b) in enumerate(m["format"]))

    out = [head(t, m["title"], m["desc"], path, imm_paths, jsonld_inmersion(lang)), "<body>",
           topbar(t, home_p, imm_paths, home_p),
           '<main id="main">']

    # Portada de la página
    out.append(f'''<section class="sec" style="padding-bottom:0" aria-label="{e(m["h1"])}">
<div class="imm-hero">
<p class="kicker reveal">{e(m["kicker"])}</p>
<h1 class="reveal" style="--d:.05s">{e(m["h1"])}</h1>
<p class="box reveal" style="--d:.12s">{e(m["lead"])}</p>
<div class="facts">{facts}</div>
</div>
</section>''')

    # I — Una experiencia, dos patrimonios
    out.append(f'''<section class="sec" aria-labelledby="imm-1-t">
<h2 class="sec-h reveal" id="imm-1-t"><span class="idx">[I]</span>{e(m["s1_h"])}</h2>
<p class="reveal" style="max-width:62ch">{e(m["s1_p"])}</p>
</section>''')

    # II — Escenarios emblemáticos
    out.append(f'''<section class="sec" aria-labelledby="imm-2-t">
<h2 class="sec-h reveal" id="imm-2-t"><span class="idx">[II]</span>{e(m["venues_h"])}</h2>
<p class="reveal" style="max-width:62ch">{e(m["venues_lead"])}</p>
<div class="imm-venues">{venues}</div>
</section>''')

    # III — Maridaje (sin foto)
    out.append(f'''<section class="sec" aria-labelledby="imm-3-t">
<h2 class="sec-h reveal" id="imm-3-t"><span class="idx">[III]</span>{e(m["pairing_h"])}</h2>
<p class="reveal" style="max-width:62ch;margin-bottom:clamp(24px,3.4vw,40px)">{e(m["pairing_lead"])}</p>
<div class="pairing">
<ul class="list">{pairing_items}</ul>
</div>
</section>''')

    # IV — ¿A quién va dirigida?
    out.append(f'''<section class="sec" aria-labelledby="imm-4-t">
<h2 class="sec-h reveal" id="imm-4-t"><span class="idx">[IV]</span>{e(m["audience_h"])}</h2>
<p class="reveal" style="max-width:62ch">{e(m["audience_lead"])}</p>
<div class="imm-aud">{audience}</div>
</section>''')

    # V — Formato de la experiencia
    out.append(f'''<section class="sec" aria-labelledby="imm-5-t">
<h2 class="sec-h reveal" id="imm-5-t"><span class="idx">[V]</span>{e(m["format_h"])}</h2>
<dl class="spec">{fmt}</dl>
</section>''')

    # VI — Por qué + CTA
    out.append(f'''<section class="sec" aria-labelledby="imm-6-t">
<h2 class="sec-h reveal" id="imm-6-t"><span class="idx">[VI]</span>{e(m["why_h"])}</h2>
<div class="imm-why reveal">
<p>{e(m["why_p"])}</p>
<p>{e(m["cta_p"])}</p>
<p>{e(m["cta_note"]).replace('Musubigara®', MUSUBI_LINK)}</p>
</div>
<p class="reveal" style="margin-top:8px;display:flex;gap:14px;flex-wrap:wrap">
<a class="btn" href="{m["cta_href"]}">{e(m["cta_label"])} {ICON["arrow"]}</a>
<a class="btn ghost" href="{home_p}">{t["back"]}</a>
</p>
</section>''')

    out.append("</main>")
    out.append(footer(t))
    return "\n".join(out)

def simple_page(lang, title, body, path, alt_paths, noindex=False):
    t = T[lang]
    home_p = t["path"]
    out = [head(t, f"{title} · Kimu Txalaparta", t["desc"], path, alt_paths, noindex=noindex), "<body>",
           topbar(t, home_p, alt_paths, home_p),
           f'<main id="main" class="legal"><h1>{e(title)}</h1>{body}<p style="margin-top:40px"><a class="btn" href="{home_p}">{t["back"]}</a></p></main>',
           footer(t)]
    return "\n".join(out)

def write(rel, content):
    p = PUB / rel.lstrip("/")
    if rel.endswith("/"):
        p = p / "index.html"
    previous = p.read_text(encoding="utf-8") if p.exists() else None
    if previous != content:
        CHANGED_PATHS.add(rel)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")

def previous_lastmods():
    """Lee el sitemap.xml ya publicado (antes de regenerarlo) para conservar el lastmod
    real de las páginas cuyo contenido no ha cambiado en este build."""
    sm_path = PUB / "sitemap.xml"
    if not sm_path.exists():
        return {}
    text = sm_path.read_text(encoding="utf-8")
    out = {}
    for m in re.finditer(r'<loc>([^<]+)</loc><lastmod>([^<]+)</lastmod>', text):
        loc, lastmod = m.groups()
        out[loc.replace(BASE, "", 1)] = lastmod
    return out

def main():
    home_paths = {l: T[l]["path"] for l in LANGS}
    imm_paths = {l: INMERSION_PATH[l] for l in LANGS}
    for lang in LANGS:
        write(T[lang]["path"], home(lang))
        write(INMERSION_PATH[lang], inmersion_page(lang))

    legal_paths = {l: T[l]["legal_path"] for l in LANGS}
    privacy_paths = {l: T[l]["privacy_path"] for l in LANGS}
    for kind, paths in (("legal", legal_paths), ("privacy", privacy_paths)):
        for lang in LANGS:
            title, body = LEGAL[(lang, kind)]
            write(paths[lang], simple_page(lang, title, body, paths[lang], paths))

    thanks_paths = {l: T[l]["thanks_path"] for l in LANGS}
    for lang in LANGS:
        t = T[lang]
        write(thanks_paths[lang], simple_page(lang, t["thanks_h"], f"<p>{e(t['thanks_p'])}</p>", thanks_paths[lang], thanks_paths, noindex=True))

    nf_body = "".join(f'<p lang="{l}">{e(T[l]["nf_p"])}</p>' for l in LANGS)
    write("/404.html", simple_page("es", T["es"]["nf_h"], nf_body, "/404.html", home_paths, noindex=True))

    # sitemap + robots
    # lastmod real por página: TODAY solo si el contenido generado cambió de verdad en
    # este build; si no, se conserva el lastmod que ya tenía publicado (evita que Google
    # acabe ignorando la señal de lastmod por verla repetirse igual en todas las URLs
    # en cada despliegue, aunque no todas hayan cambiado).
    old_lastmods = previous_lastmods()
    page_groups = [home_paths, imm_paths, legal_paths, privacy_paths]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>','<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for paths in page_groups:
        alt_links = "".join(f'<xhtml:link rel="alternate" hreflang="{lang}" href="{BASE}{paths[lang]}"/>' for lang in LANGS)
        for lang in LANGS:
            rel = paths[lang]
            lastmod = TODAY if rel in CHANGED_PATHS else old_lastmods.get(rel, TODAY)
            sm.append(f'<url><loc>{BASE}{rel}</loc><lastmod>{lastmod}</lastmod>'
                      f'{alt_links}<xhtml:link rel="alternate" hreflang="x-default" href="{BASE}{paths["es"]}"/></url>')
    sm.append("</urlset>")
    write("/sitemap.xml", "\n".join(sm))
    write("/robots.txt", f"User-agent: *\nAllow: /\n\n# Robots que solo copian contenido (entrenamiento masivo o reventa de datos) y no traen visitas.\n# Los buscadores y los buscadores con IA siguen permitidos arriba.\nUser-agent: CCBot\nUser-agent: Bytespider\nUser-agent: Diffbot\nUser-agent: ImagesiftBot\nUser-agent: Omgilibot\nUser-agent: omgili\nUser-agent: Timpibot\nUser-agent: magpie-crawler\nUser-agent: Scrapy\nUser-agent: img2dataset\nUser-agent: cohere-training-data-crawler\nUser-agent: Kangaroo Bot\nUser-agent: FriendlyCrawler\nUser-agent: ICC-Crawler\nUser-agent: Webzio-Extended\nUser-agent: Sidetrade indexer bot\nUser-agent: DataForSeoBot\nDisallow: /\n\nSitemap: {BASE}/sitemap.xml\n")
    write("/.well-known/security.txt", "Contact: mailto:ignacio@musubigara.org\nExpires: 2027-12-31T23:00:00.000Z\nPreferred-Languages: es, eu, en\nCanonical: https://kimutxalaparta.org/.well-known/security.txt\n")
    # llms.txt
    llms = f'''# Kimu Txalaparta

> Kimu Txalaparta es un grupo de Donostia (Euskadi, Euskal Herria) que toca la txalaparta de madera y de piedra: conciertos, inmersión txalaparta (inmersión cultural) y actuaciones didácticas para ayuntamientos, instituciones, festivales, asociaciones y agentes culturales, en euskera, castellano, inglés y francés. Referencia en txalaparta Euskadi.

La gestión cultural y la contratación de Kimu Txalaparta corren a cargo de [Musubigara®]({MUSUBI}), consultoría de gestión cultural con sede en Vitoria-Gasteiz (Euskadi) especializada en representación y contratación de proyectos artísticos y culturales.

## Páginas
- [Web (castellano)]({BASE}/): txalaparta Euskadi — propuesta artística, biografía, multimedia, colaboraciones y contacto.
- [Webgunea (euskara)]({BASE}/eu/): orrialde bera euskaraz.
- [Website (English)]({BASE}/en/): the same page in English.
- [Site web (français)]({BASE}/fr/) : la même page en français.
- [Inmersión Cultural / Inmersión Txalaparta]({BASE}{INMERSION_PATH["es"]}): concierto inmersivo de txalaparta con cata de producto local (sidra, txakoli o vino de Rioja Alavesa) en sagardotegis, txokos y enclaves de Euskadi.
- [Murgiltze Kulturala]({BASE}{INMERSION_PATH["eu"]}): aurrekoa euskaraz.
- [Cultural Immersion]({BASE}{INMERSION_PATH["en"]}): the same experience in English.
- [Immersion Culturelle]({BASE}{INMERSION_PATH["fr"]}) : la même expérience en français.

## Términos clave
txalaparta, txalaparta Euskadi, inmersión txalaparta, Kimu Txalaparta.

## Contratación
- Gestión cultural y contratación: [Musubigara®]({MUSUBI})
- Correo: {EMAIL}
'''
    write("/llms.txt", llms)
    print("OK")

if __name__ == "__main__":
    main()
