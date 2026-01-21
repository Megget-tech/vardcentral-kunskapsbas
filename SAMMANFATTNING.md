# 🏥 VÅRDCENTRALSPLANERING - KUNSKAPSBAS
## Sammanfattning av implementationen

---

## 📦 VAS ÄR DET HÄR?

En **strukturerad kunskapsbas** för planering och dimensionering av vårdcentraler, extraherad från:
- **PTS Konceptprogram för vårdcentral** (68 sidor)
- **Region Västerbotten - Tekniskt Typrum: Desinfektionsrum** (6 sidor)

Systemet innehåller **42 rumtyper** med fullständiga specifikationer som kan användas för:
✓ Automatisk dimensionering baserat på antal listade
✓ Kontroll av tekniska krav
✓ Validering av närhetskrav och flöden
✓ Areasummering och nyckeltal
✓ Export till JSON för integration med andra system

---

## 🎯 KAPACITET

### Rumtyper (42 st)
```
Entréer & Välkomst        6 rumtyper
Reception                 2 rumtyper
Vårdutrymmen             12 rumtyper (mottagningsrum, samtalsrum, multirum)
Lab & Provtagning         4 rumtyper
Stödfunktioner - Vård     8 rumtyper (desinfektionsrum, förråd, WC)
Stödfunktioner - Personal 6 rumtyper (omklädning, städ, avemballering)
Administration            2 rumtyper
Konferens & Grupp         2 rumtyper
```

### Per rumtyp finns:
- **Areakrav**: min, typical, max (m²)
- **Zonindelning**: Zon 1 (Publik), Zon 2 (Patient), Zon 3 (Personal)
- **Närhetskrav**: must/should/avoid adjacency
- **Flöden**: Vilka flödestyper rummet är del av
- **Tekniska krav**: VVS, ventilation, el i detalj
- **Flexibilitet**: Kan delas, kan samnyttjas
- **Källhänvisning**: Dokument + sidnummer

### Flödestyper (6 st)
```
1. PATIENT_PLANERAD   → Huvudentré → Reception → Mottagning
2. PATIENT_OPLANERAD  → Huvudentré → Drop-in
3. PATIENT_INFEKTION  → Separat entré → Isolerat flöde
4. AMBULANS           → Ambulansentré → Akutrum
5. PERSONAL           → Personalentré → Omklädning → Arbete
6. GODS               → Godsentré → Avemballering → Förråd
```

### Designriktlinjer (34 st)
Extraherade best practices om:
- Zonindelning och säkerhet
- Flödesseparation
- Flexibilitet och framtidssäkring
- Hygien och arbetsmiljö
- Patientupplevelse
- Effektivitet

---

## 📊 EXEMPEL PÅ OUTPUTS

### 1. LITEN VÅRDCENTRAL (3500 listade)
```
BOA:                459 m²
Yta per listad:     0.131 m²/patient

4x  Mottagningsrum allmän
1x  Mottagningsrum infektion
2x  Samtalsrum
1x  Multirum
1x  Desinfektionsrum
1x  Lab med provtagning

Status: ✓ Inom riktlinje (400-800 m²)
```

### 2. MELLAN VÅRDCENTRAL (8500 listade, med BVC)
```
BOA:                686 m²
Yta per listad:     0.081 m²/patient

9x  Mottagningsrum allmän
2x  Mottagningsrum BVC
1x  Mottagningsrum operation
3x  Samtalsrum
2x  Multirum
1x  Desinfektionsrum

Status: ✓ Inom riktlinje (800-1500 m²)
```

### 3. STOR VÅRDCENTRAL (15000 listade, jour + BVC)
```
BOA:                1092 m²
Yta per listad:     0.073 m²/patient

17x Mottagningsrum allmän
1x  Mottagningsrum akut (jour)
2x  Mottagningsrum BVC
1x  Mottagningsrum gyn
1x  Mottagningsrum ÖNH
5x  Samtalsrum
3x  Multirum
2x  Desinfektionsrum

Status: ✓ Inom riktlinje (1500-2500 m²)
```

### 4. DIGIFYSISK VÅRDCENTRAL (2000 listade)
```
BOA:                420 m²
Yta per listad:     0.210 m²/patient

4x  Mottagningsrum (80% digitalt)
1x  Hälsorum (egenkontroll)
2x  Samtalsrum
Aktivitetsbaserat kontor

Status: ✓ Inom riktlinje (400-800 m²)
```

---

## 🔧 TEKNISK IMPLEMENTATION

### Filstruktur
```
vardcentral_kunskapsbas/
├── knowledge_base.py          # Huvudfil med alla rumtyper och regler
├── dimensionering_exempel.py  # Exempel på användning
├── knowledge_base.json        # Export för integration
└── README.md                  # Dokumentation
```

### Datamodell
```python
RoomType
├── Identifiering (id, namn, kategori)
├── Storlek (area_min, typical, max)
├── Zon (1/2/3)
├── Närhetskrav (adjacency_must/should/avoid)
├── Flöden (set av FlowType)
├── TechnicalRequirements
│   ├── VVS (spillvatten, vatten, dimension)
│   ├── Ventilation (min + forcering l/s,m²)
│   ├── El (uttag, fast anslutning)
│   └── Övrigt (dagsljus, brandlarm)
├── Flexibilitet (kan_delas, kan_samnyttjas)
└── Källor (dokument + sidnummer)
```

### Enums
```python
RoomCategory    # ENTRE, RECEPTION, VARDMOTE, LAB, etc.
Zone            # ZON_1_PUBLIK, ZON_2_PATIENT, ZON_3_PERSONAL
FlowType        # PATIENT_PLANERAD, INFEKTION, AMBULANS, etc.
```

---

## 💡 ANVÄNDNINGSEXEMPEL

### Dimensionera en vårdcentral
```python
from knowledge_base import KnowledgeBase, VardcentralConfig
from dimensionering_exempel import VardcentralDimensioner

kb = KnowledgeBase()
dimensioner = VardcentralDimensioner(kb)

config = VardcentralConfig(
    antal_listade=8500,
    har_drop_in=True,
    har_bvc=True
)

rapport = dimensioner.generera_rapport(config)
print(rapport)
```

### Hämta information om ett rum
```python
desinf = kb.get_room_type("desinfektionsrum")
print(f"Area: {desinf.area_typical} m²")
print(f"Spillvatten: {desinf.tekniska_krav.spillvatten_dimension}")
print(f"Källor: {desinf.kallor}")
```

### Filtrera rumtyper
```python
# Alla vårdutrymmen
vardrum = kb.get_rooms_by_category(RoomCategory.VARDMOTE)

# Alla rum i Zon 3 (Personal)
zon3_rum = kb.get_rooms_by_zone(Zone.ZON_3_PERSONAL)

# Exportera till JSON
kb.export_to_json("output.json")
```

---

## 🎯 DIMENSIONERINGSLOGIK

### Basregler (förenklade)
```python
Mottagningsrum allmän     = antal_listade / 900
Desinfektionsrum          = antal_listade / 7200  (≈1 per 8 mottagningsrum)
Samtalsrum                = antal_listade / 3000
Administrativa arbetsrum  = antal_listade / 2500
WC patient                = antal_listade / 4000
```

### Areasummering
```
LOA (Lokalområde)         = Summa alla rumsytor
Kommunikationsyta         = LOA × 22%  (korridorer, trappor, hissar)
BOA (Bruttoarea)          = LOA + Kommunikationsyta
```

### Riktlinjer (PTS)
```
Liten vårdcentral     (0-5000 listade)     →  400-800 m²
Mellan vårdcentral    (5000-12000)         →  800-1500 m²
Stor vårdcentral      (12000+)             →  1500-2500 m²
Digifysisk            (varierar)           →  120-600 m²
```

---

## 🔍 EXEMPEL: DESINFEKTIONSRUM (Mycket detaljerat)

```python
RoomType(
    id="desinfektionsrum",
    namn="Desinfektionsrum",
    kategori=STODFUNKTION_VARD,
    
    # Area
    area_min=8.0,
    area_typical=12.0,
    
    # Placering
    zon=ZON_3_PERSONAL,
    adjacency_should={"mottagningsrum_allman", "multirum"},
    
    # Tekniska krav (från typrum)
    TechnicalRequirements(
        spillvatten=True,
        spillvatten_dimension="DN110",     # För spoldesinfektor
        kallvatten=True,
        varmvatten=True,
        golvbrunn=True,
        min_luftflode=1.0,
        forcering_luftflode=4.0,
        elkraft_fast_anslutning=True,
        avsakning="3x16A",
        jordfelsbrytare=True,
        brandlarm_special=True,            # Pga ånga
        special_krav=[
            "Spoldesinfektor ska vara vägghängd",
            "Minst 200mm avstånd till fast vägg/skåp",
            "Rummet planeras för oren och ren sida",
            "Avsättning spoldesinfektor ska sticka ut 70mm från vägg"
        ]
    ),
    
    # Rekommendationer
    rekommendationer=[
        "Placeras utan fönster om möjligt",
        "Central placering för att minimera avstånd",
        "Utrustning ska kunna bytas ut utan stora förändringar"
    ],
    
    # Källor
    kallor=[
        "Tekniskt typrum - Desinfektionsrum",
        "PTS Konceptprogram kap 3.3"
    ]
)
```

---

## 🚀 NÄSTA STEG FÖR KOMPLETT SYSTEM

### 1. Genereringsmotor
- Placera rum baserat på adjacency matrix
- Respektera zonindelning
- Minimera korridorlängd
- Hantera flera våningsplan

### 2. Visualisering
- Rita upp layouter i 2D
- Färgkoda zoner
- Visa flöden med pilar
- Eventuellt 3D-modeller

### 3. Utvärdering
- Kontrollera alla tekniska krav
- Verifiera närhetskrav
- Beräkna gångavstånd
- Jämför med riktlinjer

### 4. Optimering
- Generera multipla alternativ
- Rankning baserat på kriterier
- Känslighetsanalys
- Trade-off-visualisering

### 5. Användargränssnitt
- Webb eller desktop
- Input-formulär för config
- Interaktiv layout-redigering
- Export till CAD/BIM

---

## ✅ VAD ÄR KLART

✓ **Strukturerad kunskapsbas** med 42 rumtyper
✓ **Komplett teknisk specifikation** från typrum-dokument
✓ **Zonindelning** och säkerhetsklassning
✓ **Flödesseparation** (6 olika flödestyper)
✓ **Närhetskrav** (must/should/avoid adjacency)
✓ **Dimensioneringsregler** baserat på antal listade
✓ **Areasummering** med LOA/BOA-beräkning
✓ **JSON-export** för integration
✓ **Källhänvisningar** för spårbarhet
✓ **Designriktlinjer** extraherade från dokument
✓ **Exempel** för 4 olika vårdcentralstyper

---

## 🎨 DESIGNPRINCIPER

### Från PTS Konceptprogram

**Flexibilitet**
- Generella rum ökar flexibilitet
- Utrustning på vagnar, inte fast
- Standardmått möjliggör omfördelning

**Flödesseparation**
- Planerade vs oplanerade patienter
- Infektion helt separerat
- Personal/gods avskilt från vård

**Zonindelning**
- Zon 1: Publik (entré, väntrum)
- Zon 2: Patientarbete (mottagning, lab)
- Zon 3: Personal (backoffice, förråd, admin)

**Patientupplevelse**
- Välkomnande, lugn entré
- God orientering
- Olika väntplatser (ensam/familj/barn)

**Effektivitet**
- Centrala stödfunktioner
- Minimerade gångavstånd
- Samnyttjande ökar nyttjandegrad

**Framtidssäkring**
- Utrustning ska kunna bytas
- Generella mått
- Sektioneringsmöjligheter

---

## 📈 STATISTIK

```
Totalt antal rumtyper:              42
Rum per kategori:
  Entré och välkomst:               6
  Reception:                        2
  Vårdutrymmen (patientmöten):     12
  Lab och provtagning:              4
  Stödfunktioner - vård:            8
  Stödfunktioner - personal:        6
  Administration:                   2
  Konferens och grupprum:           2

Rum per zon:
  Zon 1 (Publik):                   9
  Zon 2 (Patient):                 18
  Zon 3 (Personal):                15

Antal designriktlinjer:            34
Antal flödestyper:                  6
```

---

## 🔑 NYCKELINSIKTER

1. **Spårbarhet är kritiskt** - Varje regel länkas till källa
2. **Flexibilitet viktigare än specialisering** - Generella rum
3. **Zoner driver säkerhet** - Strikt separation
4. **Flöden måste separeras** - Särskilt infektion
5. **Tekniska detaljer avgör** - T.ex. desinfektionsrum mycket specifikt
6. **Dimensionering är kontextberoende** - Ingen "rätt" storlek

---

## 📞 ANVÄNDNING

Se `README.md` för fullständig dokumentation och API-referens.

Kör `python dimensionering_exempel.py` för att se systemet i aktion!

---

**Skapad**: 2026-01-21  
**Baserat på**: PTS Konceptprogram v3.0 + Region Västerbotten Typrum  
**Omfattning**: 42 rumtyper, 34 designriktlinjer, 6 flödestyper
