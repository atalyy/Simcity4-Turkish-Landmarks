"""Single source of truth for all 11 remaining SC4 Turkish Landmarks Expansion Pack specs.
Galata Kulesi (0x9B4001xx) is already approved and preserved untouched.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class LandmarkSpec:
    slug: str              # folder / file stem under assets & previews
    module: str            # Plugins subfolder & SC4 file stem
    version: str           # v0.1 | v0.2 | v0.3
    ns: int                # base namespace (e.g. 0x9B400200)
    lot_tiles: tuple       # (width, depth) in 16m SC4 tiles
    size_m: tuple          # (width, height, depth) OccupantSize in metres
    lod_min: tuple         # Blender LOD min (x, y, z)
    lod_max: tuple         # Blender LOD max (x, y, z)
    name: str              # Bilingual UserVisibleName
    desc: str              # Bilingual ItemDescription
    plop_cost: int
    bulldoze_cost: int
    monthly_cost: int
    power: int
    water: int
    landmark_effect: tuple  # (magnitude, radius)
    park_effect: tuple      # (magnitude, radius)
    item_order: int
    base_tex: int = 0x25273000  # Maxis plaza paving (verified in SimCity_2.dat)
    water_placeable: bool = False


LANDMARKS = (
    # --- V0.1 ---
    LandmarkSpec(
        slug="kiz_kulesi", module="KizKulesi", version="v0.1",
        ns=0x9B400200, lot_tiles=(2, 2), size_m=(31.0, 26.0, 31.0),
        lod_min=(-15.5, -15.5, 0.0), lod_max=(15.5, 15.5, 26.0),
        name="Kız Kulesi / Maiden's Tower",
        desc=(
            "İstanbul Boğazı'nın simgesi, tarihi ada kalesi ve deniz feneri. "
            "Sekizgen taş sur, iskele, silindirik gövde ve kurşun kubbeli feneriyle gece aydınlatmalıdır.\n"
            "Iconic historic islet tower on the Bosphorus with stone sea wall, pier, cylindrical shaft, "
            "and illuminated lantern dome."
        ),
        plop_cost=48000, bulldoze_cost=4500, monthly_cost=135,
        power=16, water=10, landmark_effect=(60, 24), park_effect=(22, 14),
        item_order=0x310, base_tex=0x251C2000, water_placeable=True,
    ),
    LandmarkSpec(
        slug="kiz_kulesi_kara", module="KizKulesiKara", version="v0.1",
        ns=0x9B400E00, lot_tiles=(2, 2), size_m=(31.0, 26.0, 31.0),
        lod_min=(-15.5, -15.5, 0.0), lod_max=(15.5, 15.5, 26.0),
        name="Kız Kulesi (Kara/Ada) / Maiden's Tower (Land)",
        desc=(
            "Kız Kulesi'nin kıyı veya düz kara arazisine yerleştirilebilen alternatif küçük ada sürümü.\n"
            "Alternative land-placeable islet edition of Maiden's Tower for shorelines or flat terrain."
        ),
        plop_cost=48000, bulldoze_cost=4500, monthly_cost=135,
        power=16, water=10, landmark_effect=(60, 24), park_effect=(22, 14),
        item_order=0x315, base_tex=0x251C2000, water_placeable=False,
    ),
    LandmarkSpec(
        slug="anitkabir", module="Anitkabir", version="v0.1",
        ns=0x9B400300, lot_tiles=(5, 4), size_m=(78.0, 24.0, 62.0),
        lod_min=(-39.0, -31.0, 0.0), lod_max=(39.0, 31.0, 24.0),
        name="Anıtkabir (Tam Yerleşke / Full Campus)",
        desc=(
            "Türkiye Cumhuriyeti'nin kurucusu Mustafa Kemal Atatürk'ün Ankara'daki anıt mezarı. "
            "Şeref Holü, Aslanlı Yol, Tören Meydanı, sütunlu revaklar ve Türk bayrağı ile tam yerleşke.\n"
            "Monumental mausoleum of Mustafa Kemal Atatürk in Ankara featuring the Hall of Honor, "
            "Road of Lions, Ceremonial Plaza, colonnades, and Turkish flag (Full 5x4 campus)."
        ),
        plop_cost=95000, bulldoze_cost=9000, monthly_cost=220,
        power=42, water=35, landmark_effect=(85, 32), park_effect=(45, 26),
        item_order=0x320, base_tex=0x25273000,
    ),
    LandmarkSpec(
        slug="anitkabir_kompakt", module="AnitkabirKompakt", version="v0.1",
        ns=0x9B400D00, lot_tiles=(3, 3), size_m=(46.0, 22.0, 46.0),
        lod_min=(-23.0, -23.0, 0.0), lod_max=(23.0, 23.0, 22.0),
        name="Anıtkabir (Kompakt / Compact 3x3)",
        desc=(
            "Anıtkabir'in şehir içi yoğun alanlar için hazırlanmış 3x3 kompakt sürümü. "
            "Mozole, merdivenler, Tören Meydanı ve Türk bayrağı ile.\n"
            "Compact 3x3 urban edition of Anıtkabir featuring the Mausoleum, grand stairs, "
            "Ceremonial Plaza, and Turkish flag."
        ),
        plop_cost=72000, bulldoze_cost=6500, monthly_cost=175,
        power=32, water=26, landmark_effect=(75, 28), park_effect=(38, 22),
        item_order=0x325, base_tex=0x25273000,
    ),
    # --- V0.2 ---
    LandmarkSpec(
        slug="ayasofya", module="Ayasofya", version="v0.2",
        ns=0x9B400400, lot_tiles=(4, 4), size_m=(62.0, 58.0, 62.0),
        lod_min=(-31.0, -31.0, 0.0), lod_max=(31.0, 31.0, 58.0),
        name="Ayasofya / Hagia Sophia",
        desc=(
            "537 yılında inşa edilen İstanbul'un dünya mirası anıtsal kubbeli yapısı. "
            "Ana kubbe, yarım kubbeler, ağır payandalar ve dört minaresiyle.\n"
            "World-heritage monumental domed basilica-mosque of Istanbul (537 AD) with great dome, "
            "semi-domes, massive buttresses, and four minarets."
        ),
        plop_cost=120000, bulldoze_cost=12000, monthly_cost=260,
        power=50, water=38, landmark_effect=(95, 36), park_effect=(35, 20),
        item_order=0x330, base_tex=0x25273000,
    ),
    LandmarkSpec(
        slug="sultanahmet_camii", module="SultanahmetCamii", version="v0.2",
        ns=0x9B400500, lot_tiles=(4, 4), size_m=(62.0, 64.0, 62.0),
        lod_min=(-31.0, -31.0, 0.0), lod_max=(31.0, 31.0, 64.0),
        name="Sultanahmet Camii / Blue Mosque",
        desc=(
            "1609-1616 yıllarında inşa edilen altı minareli Osmanlı şaheseri. "
            "Kademeli mavi-kurşun kubbeleri, revaklı avlusu ve şadırvanıyla.\n"
            "Masterpiece Ottoman mosque (1609-1616) renowned for its cascading blue-grey lead domes, "
            "six slender minarets, domed courtyard, and ablution fountain."
        ),
        plop_cost=110000, bulldoze_cost=11000, monthly_cost=240,
        power=46, water=42, landmark_effect=(90, 34), park_effect=(40, 22),
        item_order=0x340, base_tex=0x25273000,
    ),
    LandmarkSpec(
        slug="izmir_saat_kulesi", module="IzmirSaatKulesi", version="v0.2",
        ns=0x9B400600, lot_tiles=(1, 1), size_m=(14.0, 27.0, 14.0),
        lod_min=(-7.0, -7.0, 0.0), lod_max=(7.0, 7.0, 27.0),
        name="İzmir Saat Kulesi / İzmir Clock Tower",
        desc=(
            "1901 yılında Konak Meydanı'nda inşa edilen İzmir'in simgesi saat kulesi. "
            "Dört köşe çeşmesi, Mağribi kemerleri ve ışıklı kadranlarıyla.\n"
            "Iconic 1901 Ottoman clock tower in Konak Square, İzmir, with corner fountains, "
            "Moorish arches, and illuminated clock faces."
        ),
        plop_cost=22000, bulldoze_cost=2000, monthly_cost=65,
        power=8, water=12, landmark_effect=(40, 18), park_effect=(30, 16),
        item_order=0x350, base_tex=0x25273000,
    ),
    LandmarkSpec(
        slug="atakule", module="Atakule", version="v0.2",
        ns=0x9B400700, lot_tiles=(2, 2), size_m=(30.0, 126.0, 30.0),
        lod_min=(-15.0, -15.0, 0.0), lod_max=(15.0, 15.0, 126.0),
        name="Atakule",
        desc=(
            "Ankara'nın simgesi 125 metrelik modern gözlem ve iletişim kulesi. "
            "Silindirik beyaz gövde, camlı döner restoran ve kırmızı anten direğiyle.\n"
            "Ankara's iconic 125 m modern observation and communications tower with sleek white shaft, "
            "glazed revolving restaurant crown, and spire."
        ),
        plop_cost=55000, bulldoze_cost=5000, monthly_cost=150,
        power=34, water=16, landmark_effect=(65, 28), park_effect=(20, 14),
        item_order=0x360, base_tex=0x25273000,
    ),
    # --- V0.3 ---
    LandmarkSpec(
        slug="dolmabahce_sarayi", module="DolmabahceSarayi", version="v0.3",
        ns=0x9B400800, lot_tiles=(5, 3), size_m=(78.0, 36.0, 46.0),
        lod_min=(-39.0, -23.0, 0.0), lod_max=(39.0, 23.0, 36.0),
        name="Dolmabahçe Sarayı / Dolmabahçe Palace",
        desc=(
            "Boğaz kıyısında 1856'da tamamlanan görkemli Osmanlı sarayı. "
            "Muayede Salonu kubbesi, simetrik neoklasik kanatları ve bahçe terasıyla.\n"
            "Grand 1856 Bosphorus palace featuring the domed Ceremonial Hall, rhythmic neoclassical wings, "
            "and formal waterfront terrace."
        ),
        plop_cost=135000, bulldoze_cost=13500, monthly_cost=300,
        power=60, water=52, landmark_effect=(95, 38), park_effect=(50, 28),
        item_order=0x370, base_tex=0x25273000,
    ),
    LandmarkSpec(
        slug="haydarpasa_gari", module="HaydarpasaGari", version="v0.3",
        ns=0x9B400900, lot_tiles=(4, 3), size_m=(62.0, 38.0, 46.0),
        lod_min=(-31.0, -23.0, 0.0), lod_max=(31.0, 23.0, 38.0),
        name="Haydarpaşa Garı / Haydarpaşa Station",
        desc=(
            "1908 yılında inşa edilen Anadolu'ya açılan tarihi neorenesans tren garı. "
            "İki dairesel köşe kulesi, saatli alınlığı ve kırma arduvaz çatısıyla.\n"
            "Historic 1908 neo-Renaissance terminal station in Kadıköy with twin turret towers, "
            "central clock pediment, and pitched slate roof."
        ),
        plop_cost=82000, bulldoze_cost=8000, monthly_cost=190,
        power=38, water=28, landmark_effect=(75, 28), park_effect=(24, 16),
        item_order=0x380, base_tex=0x25273000,
    ),
    LandmarkSpec(
        slug="selimiye_camii", module="SelimiyeCamii", version="v0.3",
        ns=0x9B400A00, lot_tiles=(4, 4), size_m=(62.0, 72.0, 62.0),
        lod_min=(-31.0, -31.0, 0.0), lod_max=(31.0, 31.0, 72.0),
        name="Selimiye Camii / Selimiye Mosque",
        desc=(
            "Mimar Sinan'ın Edirne'deki ustalık eseri. Sekizgen kasnak üzerindeki dev tek kubbesi, "
            "üçer şerefeli dört yüksek minaresi ve revaklı avlusuyla.\n"
            "Mimar Sinan's crowning masterpiece in Edirne with its monumental single dome on an octagonal drum, "
            "four towering triple-balcony minarets, and courtyard."
        ),
        plop_cost=105000, bulldoze_cost=10500, monthly_cost=225,
        power=44, water=38, landmark_effect=(92, 34), park_effect=(38, 22),
        item_order=0x390, base_tex=0x25273000,
    ),
    LandmarkSpec(
        slug="sazova_satosu", module="SazovaSatosu", version="v0.3",
        ns=0x9B400B00, lot_tiles=(3, 3), size_m=(46.0, 34.0, 46.0),
        lod_min=(-23.0, -23.0, 0.0), lod_max=(23.0, 23.0, 34.0),
        name="Sazova Masal Şatosu / Fairy Tale Castle",
        desc=(
            "Eskişehir Sazova Parkı'nın simgesi masal şatosu. "
            "Beyaz sur duvarları, çok sayıda turkuaz-mavi konik kulesi ve altın alemleriyle.\n"
            "Whimsical Fairy Tale Castle of Sazova Park in Eskişehir featuring white stone walls, "
            "sky-blue conical turrets, and gilded spires."
        ),
        plop_cost=62000, bulldoze_cost=6000, monthly_cost=145,
        power=26, water=24, landmark_effect=(70, 26), park_effect=(48, 24),
        item_order=0x3A0, base_tex=0x251C2000,
    ),
    LandmarkSpec(
        slug="camlica_kulesi", module="CamlicaKulesi", version="v0.3",
        ns=0x9B400C00, lot_tiles=(2, 2), size_m=(30.0, 148.0, 30.0),
        lod_min=(-15.0, -15.0, 0.0), lod_max=(15.0, 15.0, 148.0),
        name="Çamlıca Kulesi / Çamlıca Tower",
        desc=(
            "İstanbul'un modern simgesi lale formlu radyo ve televizyon kulesi. "
            "Kıvrımlı beyaz kaburga gövde, camlı seyir katları ve ince anten direğiyle.\n"
            "Istanbul's futuristic tulip-inspired TV and observation tower with sculpted curved ribs, "
            "multi-level glass pods, and slender antenna spire."
        ),
        plop_cost=90000, bulldoze_cost=8500, monthly_cost=210,
        power=48, water=20, landmark_effect=(80, 32), park_effect=(22, 16),
        item_order=0x3B0, base_tex=0x25273000,
    ),
)

BY_SLUG = {s.slug: s for s in LANDMARKS}
BY_VERSION = {
    v: tuple(s for s in LANDMARKS if s.version == v)
    for v in ("v0.1", "v0.2", "v0.3")
}
