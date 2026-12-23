"""Where every picture sits in the two sheets of single pictures (pixels from the top left)."""
SIZE_B, SIZE_L = (1024, 1024), (2048, 2048)
SIGNS = [("baeckerei", "Bäckerei"), ("cafe", "Café"), ("eisdiele", "Eisdiele"), ("friseur", "Friseur"),
         ("gasthaus", "Gasthaus"), ("sandwich", "Imbiss"), ("rathaus", "Rathaus"), ("schule", "Schule"),
         ("buecherei", "Bücherei"), ("bahnhof", "Bahnhof"), ("kiosk", "Kiosk"), ("markt", "Wochenmarkt"),
         ("foerster", "Försterhaus"), ("muehle", "Mühle"), ("bauernhof", "Bauernhof"), ("spielplatz", "Spielplatz"),
         ("sandwichladen", "Sandwichladen"), ("biergarten", "Biergarten"), ("blumen", "Blumen"), ("obst", "Obst & Gemüse"), ("kaese", "Käse & Wurst"), ("baustelle", "Baustelle"),
         ("wald", "Zum Wald"), ("verkauf", "Zu verkaufen")]
CROPS = [("weizen", "Weizen"), ("karotte", "Karotten"), ("salat", "Salat"), ("kartoffel", "Kartoffeln"), ("tomate", "Tomaten"), ("erdbeere", "Erdbeeren"), ("mais", "Mais"), ("kohl", "Kohl"), ("hafer", "Hafer"),
         ("sonnenblume", "Sonnenblumen"), ("kuerbis", "Kürbisse")]   # little labels for the beds and fields, without a frame
B = {f"sign:{k}": ((i % 3) * 304, (i // 3) * 76, 304, 76) for i, (k, _) in enumerate(SIGNS)}
# The second sheet of boards (layer "boards", town-b2.webp, 1024 x 1024). Its places are written with x + 1024; k.poly sends such faces to that layer by itself.
SIGNS2 = [("eier", "Frische Eier"), ("kuh", "Kuhweide"), ("schaf", "Schafweide"), ("obstgarten", "Obstgarten"), ("huehner", "Hühnerstall"), ("milch", "Frische Milch"), ("hofkaese", "Käse")]
for i, (k, _) in enumerate(SIGNS2): B[f"sign:{k}"] = (1024 + (i % 3) * 304, (i // 3) * 76, 304, 76)
for i, (n, h) in enumerate((("menu:eis", 128), ("menu:friseur", 128), ("offen", 64), ("menu:kiosk", 128))): B[n] = (920, (0, 130, 260, 326)[i], 96, h)
for i, (k, _) in enumerate(CROPS): B[f"crop:{k}"] = (i * 88, 608, 88, 32)
# Rooms behind the windows (interiors.py): the layers "windows" and "shops", 1024 x 1024 each. The opening is the middle 80 % of its
# picture; the rest shows when you look in from the side (the loader shifts the picture by its depth).
W = {f"win:{i}": ((i % 4) * 256, (i // 4) * 512, 256, 512) for i in range(8)}
for i, n in enumerate(["brot", "cafe", "eis", "buch", "friseur", "imbiss", "klasse", "bahn"]): W[f"shop:{n}"] = ((i % 2) * 512, (i // 2) * 256, 512, 256)
x = 0
for n, w in (("louvre", 64), ("heart", 64), ("dark", 64), ("lead", 64), ("clock", 128), ("menu", 96), ("poster1", 80), ("poster2", 80), ("times", 128), ("map", 128), ("menu2", 96)):
    B[n] = (x, 640, w, 128); x += w
for i, n in enumerate(["apfel", "tomate", "karotte", "kartoffel", "salat", "brot", "kaese", "orange"]): B[f"fill:{n}"] = (i * 128, 768, 128, 128)
x = 0
for n, w in (("rail", 256), ("wire", 128), ("wheel", 128), ("lattice", 128), ("crust", 128), ("net", 128), ("water", 96)): B[n] = (x, 896, w, 128); x += w
B["white"] = (992, 896, 32, 32); B["metal"] = (992, 928, 32, 64); B["lamp"] = (992, 992, 32, 32)

# The sheet of leaves and plants (foliage.py), 2048 x 2048. Twigs grow from the middle of the lower edge of their cell.
L = {}
for i, n in enumerate(["beech0", "beech1", "birch", "oak", "linden", "fir", "pine", "shrub"]): L[n] = ((i % 4) * 512, (i // 4) * 512, 512, 512)
for i, n in enumerate(["grass0", "grass1", "grass2", "fern", "ivy", "tulip", "daisy", "lavender"]): L[n] = (i * 256, 1024, 256, 256)
for i, n in enumerate(["rose", "poppy", "leafy", "potato", "berry", "cabbage"]): L[n] = (i * 256, 1280, 256, 256)
L["row:red"] = (1536, 1280, 512, 256); L["row:mix"] = (1536, 1536, 512, 256); L["moss"] = (1536, 1792, 256, 256); L["hop"] = (1792, 1792, 256, 256)
for i, n in enumerate(["wheat", "oats", "corn", "sunflower", "reed", "tomato"]): L[n] = (i * 256, 1536, 256, 512)
for a, b in (("clump0", "beech0"), ("clump1", "beech1"), ("clump2", "linden"), ("hedge", "shrub")): L[a] = L[b]   # the old names
