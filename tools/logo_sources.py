"""Tablas de los logos de cada juego: nombre del archivo fuente (sin "-GTA...") -> archivo de la app, y de dónde sale
cada uno. Las usan tools/apply_logos.py y tools/ai_upscale_logos.py."""

FOLDER = {"GTA_III": "III", "VICE_CITY": "VC", "SAN_ANDREAS": "SA", "GTA_IV": "IV", "GTA_V": "V", "GTA_VI": "VI"}

MAP = {
    # III, VC y SA: images/<JUEGO>/logos/<ARCHIVO>.png (name_logos_iii.py, split_logos.py, split_logos_sa.py).
    "GTA_III": {s: s for s in ("HEAD", "CLASS", "KJAH", "RISE", "LIPS", "GAME", "MSX", "FLASH", "CHAT")},
    "VICE_CITY": {s: s for s in ("WILD", "FLASH", "KCHAT", "FEVER", "VROCK", "VCPR", "ESPANT", "EMOTION", "WAVE")},
    "SAN_ANDREAS": {s: s for s in ("PLAYBACK", "KROSE", "KDST", "BOUNCE", "SFUR", "RLS", "RADIOX", "CSR", "KJAH", "MASTER", "WCTR")},
    "GTA_IV": {"MassiveBSoundsystem": "MASSIVEB", "LibertyRockRadio": "LRR", "TheVibe98.8": "VIBE", "InternationalFunk99": "IF99",
               "TheBeat": "BEAT", "TheClassics": "CLASSICS", "JazzNationRadio": "JAZZ", "K109TheStudio": "K109", "VladivostokFM": "VLAD",
               "WKTTRadio": "WKTT", "ElectroChoc": "ELECTRO", "LibertyCityHardcore": "LCHC", "FusionFM": "FUSION", "TheJourney": "JOURNEY",
               "RadioBroker": "BROKER", "SanJuanSounds": "SANJUAN", "TuffGong": "TUFFGONG", "Integrity": "INTEGRITY",
               "PublicLibertyRadio": "PLR", "IndependenceFM": "INDEP", "RamJam_FM": "RAMJAM", "ViceCityFM": "VCFM", "Self-Actualization_FM": "SELFACT"},
    "GTA_V": {"LosSantosRockRadio": "LSRR", "NonStopPopFM": "NONSTOP", "RadioLosSantos": "RLS", "ChannelX": "CHANNELX", "WCTR": "WCTR",
              "RebelRadio": "REBEL", "SoulwaxFM": "SOULWAX", "EastLosFM": "EASTLOS", "WestCoastClassics": "WCC", "TheBlueArk": "BLUEARK",
              "WorldwideFM": "WORLDWIDE", "FlyLoFM": "FLYLO", "TheLowdown91.1": "LOWDOWN", "RadioMirrorPark": "MIRROR", "Space103.2": "SPACE",
              "VinewoodBoulevardRadio": "VINEWOOD", "BlaineCountyTalkRadio": "BLAINE", "TheLab": "LAB", "BlondedLosSantos97.8FM": "BLONDED",
              "LSUR": "LSUR"},
    "GTA_VI": {"ViceCityRapRadio": "VCRR", "DirtySouthClassics": "DIRTYSOUTH", "HoneyFM": "HONEY", "CocoteoFM": "COCOTEO", "LaOla": "LAOLA",
               "AfroBankFM": "AFROBANK", "RadioOnU": "ONU", "FlashFM": "FLASH", "Emotion983": "EMOTION", "ViceCityFM": "VCFM", "VRock": "VROCK",
               "TheChamber1066": "CHAMBER", "BackCountryRadio": "BACKCOUNTRY", "GlorianaBluesRadio": "GLORIANA", "StockyardFM": "STOCKYARD",
               "CircoLocoRecordsRadio": "CIRCOLOCO", "WorldWideFM": "WORLDWIDE", "KaleidoscopeFM": "KALEIDO", "LeonidaJazzRadio": "JAZZ",
               "SymphonyFM": "SYMPHONY", "WKTTTalkRadio": "WKTT", "TheWipe": "WIPE", "TheVaultRadio": "VAULT",
               "TheSniperOfLaPerle": "SNIPER", "ThrillbillyMudClubRadio": "THRILLBILLY"},
}

# De dónde sale el logo chico de cada juego (images/<JUEGO>/logos).
SOURCE = {
    "GTA_III": "textura del juego (images/III/logos/fe_radioN.png, 256 px)",
    "VICE_CITY": "lámina images/VC/VC-radio-logos.png",
    "SAN_ANDREAS": "lámina images/SA/GTASARadiosLogos.png",
    "GTA_IV": "gta.wiki",
    "GTA_V": "gta.wiki (SVG)",
}
# Versiones en alta (images/<JUEGO>/logos-hd/<ARCHIVO>.svg|png): archivo de gta.wiki del que salen.
HD = {
    "GTA_III": {"KJAH": "K-JahRadio-GTAIII-Logo.svg", "CHAT": "ChatterboxFM-GTAIII-Logo.svg", "FLASH": "FlashbackFM-GTA3-logo.png"},
    "VICE_CITY": {"KCHAT": "KChat-GTAVC-Logo.svg", "ESPANT": "RadioEspantoso-GTAVC-Logo.svg", "EMOTION": "Emotion98.3-GTAVC-Logo.svg",
                  "WAVE": "Wave103-GTAVC-Logo.svg", "VROCK": "V-Rock-GTAVC-Logo.svg", "FEVER": "Fever105-GTAVC-Logo.png"},
    "SAN_ANDREAS": {"CSR": "CSR1039-GTASA-Logo.png", "MASTER": "MasterSounds983-GTASA-Logo.png", "KJAH": "KJAHWest-GTASA-Logo.png",
                    "WCTR": "WCTR-GTASA-Logo.png", "KROSE": "K-Rose-GTASA-Logo.svg"},
}
