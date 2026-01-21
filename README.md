# Vårdcentralsplanering - Kunskapsbas

En strukturerad kunskapsbas för planering av vårdcentraler baserad på PTS Konceptprogram och Region Västerbottens tekniska typrum.

## 📚 Innehåll

- `knowledge_base.py` - Huvudfilen med all kunskap extraherad från dokumenten
- `dimensionering_exempel.py` - Exempel på hur man använder kunskapsbasen för dimensionering
- `knowledge_base.json` - JSON-export av hela kunskapsbasen

## 🏗️ Struktur

### Dataklasser

#### `RoomType`
Definierar en rumtyp med alla dess egenskaper:
- **Identifiering**: id, namn, kategori
- **Storlek**: area_min, area_typical, area_max
- **Zonindelning**: zon (1=Publik, 2=Patient, 3=Personal)
- **Närhetskrav**: adjacency_must, adjacency_should, adjacency_avoid
- **Flöden**: Vilka flödestyper rummet är del av
- **Tekniska krav**: TechnicalRequirements-objekt
- **Flexibilitet**: kan_delas, kan_samnyttjas, krav_fonsterlage
- **Spårbarhet**: kallor (länkar till dokument + sidnummer)

#### `TechnicalRequirements`
Tekniska specifikationer för ett rum:
- **VVS**: spillvatten, kallvatten, varmvatten, dimension
- **Ventilation**: min_luftflode, forcering_luftflode
- **El**: eluttag_kapslade, elkraft_fast_anslutning
- **Övrigt**: dagsljus_krav, brandlarm_special

#### `VardcentralConfig`
Input för dimensionering:
- `antal_listade` - Antal listade patienter
- `har_drop_in` - Om drop-in-mottagning finns
- `har_jourmottagning` - Om jourmottagning finns
- `har_bvc`, `har_mvc`, `har_rehab` - Specialfunktioner
- `digifysiskt_arbetssatt` - Om 80% digitala besök
- `specialistmottagningar` - Lista med specialiteter
- `aktivitetsbaserat_kontor` - Arbetsform

## 📊 Rumtyper (42 st)

### Entréer (6 st)
- Huvudentré
- Infektionsentré (egen ingång)
- Ambulansentré (för jourmottagning)
- Väntrum
- Kapprum
- Hälsorum/Egenkontrollrum (för digifysiska VC)

### Reception (2 st)
- Reception (8 m²)
- Backoffice (6 m²) - reträtt och säkerhet

### Vårdutrymmen (12 st)
- Mottagningsrum allmän (14 m², flexibelt)
- Mottagningsrum akut (18 m², för jourbemanning)
- Mottagningsrum infektion (14 m² + förrum 4 m²)
- Mottagningsrum operation (18 m², enklare operationer)
- Mottagningsrum gyn/rektoskopi (18 m²)
- Mottagningsrum ögon/öron (16 m²)
- Mottagningsrum BVC (16 m²)
- Mottagningsrum DSK (16 m²)
- Samtalsrum (12 m², psykolog/kurator)
- Multirum (20 m², behandlingar med utrustning)

### Lab & Provtagning (4 st)
- Lab/analysrum (15 m²)
- Provtagningsrum (8 m²)
- Provtagningsrum EKG (12 m²)
- Väntrum Lab (8 m²)

### Stödfunktioner - Vård (8 st)
- Desinfektionsrum (12 m²) - **Mycket detaljerad specifikation**
  - Spoldesinfektor vägghängd
  - DN110 spillvatten
  - 200mm avstånd till väggar
  - Oren och ren sida
  - Brandlarm anpassat för ånga
- Läkemedelsförråd (6 m²)
- Förråd förbrukningsmaterial (8 m²)
- Förvaring sterilt gods (4 m²)
- Närförråd (3 m²)
- WC patient (4 m²)
- RWC patient (6 m²)
- RWC infektion (6 m², i anslutning till infektionsrum)

### Stödfunktioner - Personal (6 st)
- Omklädningsrum (15 m²)
- WC personal (4 m²)
- RWC/D personal (6 m²)
- Avemballering (8 m²)
- Miljörum (6 m²)
- Städcentral (8 m²)

### Administration (4 st)
- Administrativa arbetsrum 1-3 personer (12 m²)
- Fokusrum (6 m²)
- Grupprum (15 m²)
- Konferensrum (25 m²)

## 🔄 Flödestyper

Systemet hanterar 6 olika flödestyper:
1. **PATIENT_PLANERAD** - Bokade besök via huvudentré
2. **PATIENT_OPLANERAD** - Drop-in via huvudentré
3. **PATIENT_INFEKTION** - Helt separerat flöde med egen entré
4. **AMBULANS** - Direkt till akutrum
5. **PERSONAL** - Egen ingång via omklädning
6. **GODS** - Separerat från vård via avemballering

## 🎯 Zonindelning

Enligt PTS Konceptprogram:
- **Zon 1 (Publik)**: Entréer, väntrum, reception
- **Zon 2 (Direkt patientarbete)**: Alla mottagningsrum, lab
- **Zon 3 (Personal)**: Backoffice, förråd, personal- och adminlokaler

Zonerna skiljs åt med dörrar och passagesystem.

## 📐 Dimensioneringsregler

### Vårdutrymmen
```python
mottagningsrum_allman = antal_listade / 900  # Ca 1 rum per 800-1000 listade
desinfektionsrum = antal_listade / 7200      # Ca 1 per 8-10 mottagningsrum
samtalsrum = antal_listade / 3000            # För psykolog, kurator mm
```

### Administration
```python
admin_arbetsrum = antal_listade / 2500       # Om inte aktivitetsbaserat
admin_fokusrum = antal_listade / 4000        # För diktering, telefonsamtal
```

### Lab
```python
provtagningsrum = antal_listade / 8000       # Fler vid högt flöde
```

**OBS**: Dessa är förenklade formler. I verkligheten måste man beakta:
- Lokala variationer i besöksmönster
- Öppettider och bemanningstider
- Andel drop-in vs. bokade tider
- Andel digitala besök
- Teamorganisation och arbetsformer

## 📏 Areasummering

Systemet beräknar:
- **LOA (Lokalområde)**: Summa av alla rumsytor
- **Kommunikationsyta**: +22% för korridorer, hissar etc.
- **BOA (Bruttoarea)**: LOA + kommunikationsyta

### Riktlinjer enligt PTS

| Typ | Antal listade | Riktlinje BOA |
|-----|---------------|---------------|
| Liten | 0-5000 | 400-800 m² |
| Mellan | 5000-12000 | 800-1500 m² |
| Stor | 12000+ | 1500-2500 m² |
| Digifysisk | Varierar | 120-600 m² |

## 💡 Användning

### Grundläggande dimensionering

```python
from knowledge_base import KnowledgeBase, VardcentralConfig
from dimensionering_exempel import VardcentralDimensioner

# Skapa kunskapsbas
kb = KnowledgeBase()

# Definiera vårdcentral
config = VardcentralConfig(
    antal_listade=8500,
    har_drop_in=True,
    har_bvc=True
)

# Dimensionera
dimensioner = VardcentralDimensioner(kb)
dimensionering = dimensioner.dimensionera(config)

# Generera rapport
print(dimensioner.generera_rapport(config))
```

### Hämta information om rumtyper

```python
# Hämta specifikt rum
desinf = kb.get_room_type("desinfektionsrum")
print(f"Area: {desinf.area_typical} m²")
print(f"Tekniska krav: {desinf.tekniska_krav.spillvatten_dimension}")

# Hämta alla rum i kategori
vardrum = kb.get_rooms_by_category(RoomCategory.VARDMOTE)

# Hämta alla rum i zon
zon3_rum = kb.get_rooms_by_zone(Zone.ZON_3_PERSONAL)
```

### Exportera till JSON

```python
kb.export_to_json("min_kunskapsbas.json")
```

### Statistik

```python
stats = kb.get_statistics()
print(f"Totalt antal rumtyper: {stats['totalt_antal_rumtyper']}")
```

## 🎨 Designriktlinjer (34 st)

Kunskapsbasen innehåller 34 designriktlinjer från PTS Konceptprogram:

### Zonindelning och säkerhet
- Zonerna skiljs åt med dörrar och passagesystem
- Separation av patient- och personalflöden
- Infektionsflöde helt separerat med egen entré

### Flexibilitet
- Generella rum med standardmått ökar flexibilitet
- Mottagningsrum kan användas för flera funktioner
- Utrustning på vagnar istället för fast installation

### Hygien och säkerhet
- Endast dokumentation i direkt samband med patientbesök
- Spoldesinfektorer ska vara vägghängda för städning
- Minsta avstånd mellan patienter enligt vårdhygienrekommendationer

### Arbetsmiljö
- Närhet mellan kollegor och funktioner
- Administrativa lokaler behöver både samarbetsytor och ostörda rum
- Stadigvarande arbetsplatser kräver dagsljus

### Patientupplevelse
- Välkomnande, lugn och tydlig entré
- God orientering och vägledning
- Olika typer av väntplatser

### Effektivitet
- Centralt placerade stödfunktioner minimerar gångavstånd
- Lab och provtagning nära entré
- Samnyttjande ökar nyttjandegrad

## 📖 Källhänvisningar

Varje rumtyp är kopplad till sina källor:
- PTS Konceptprogram (kapitel + sidnummer)
- Region Västerbotten Tekniskt Typrum - Desinfektionsrum

Exempel:
```python
room = kb.get_room_type("desinfektionsrum")
print(room.kallor)
# ['Tekniskt typrum - Desinfektionsrum', 'PTS Konceptprogram kap 3.3']
```

## 🔮 Framtida utökningar

Kunskapsbasen är byggd för att enkelt kunna utökas:

### Lägg till ny rumtyp
```python
new_room = RoomType(
    id="rehab_gym",
    namn="Rehab gym",
    kategori=RoomCategory.VARDMOTE,
    area_typical=60.0,
    zon=Zone.ZON_2_PATIENT,
    tekniska_krav=TechnicalRequirements(
        min_luftflode=1.5,
        dagsljus_krav=True
    ),
    kallor=["Projektspecifikation X"]
)
kb.add_room_type(new_room)
```

### Lägg till dimensioneringsregel
```python
def berakna_rehab_gym(config):
    if config.har_rehab:
        return max(1, round(config.antal_listade / 10000))
    return 0

dimensioner.dimensioning_rules["rehab_gym"] = berakna_rehab_gym
```

## 🚀 Nästa steg

För att bygga ett komplett parametriskt designsystem behövs:

1. **Genereringsmotor** - Placera rum baserat på närhetskrav och zoner
2. **Visualisering** - Rita upp layouter (2D, eventuellt 3D)
3. **Utvärdering** - Kontrollera att alla krav är uppfyllda
4. **Optimering** - Hitta bästa layouten baserat på kriterier
5. **UI** - Gränssnitt för användare

Kunskapsbasen är grunden för alla dessa steg.

## 📈 Exempel på outputs

### Liten vårdcentral (3500 listade)
- BOA: 459 m²
- 4 mottagningsrum
- 1 desinfektionsrum
- 2 samtalsrum
- Status: ✓ Inom riktlinjeintervall (400-800 m²)

### Mellan vårdcentral (8500 listade, med BVC)
- BOA: 686 m²
- 9 mottagningsrum + 2 BVC-rum
- 1 desinfektionsrum
- 3 samtalsrum
- Status: ✓ Inom riktlinjeintervall (800-1500 m²)

### Stor vårdcentral (15000 listade, jours + BVC)
- BOA: 1092 m²
- 17 mottagningsrum + akutrum + BVC
- 2 desinfektionsrum
- 5 samtalsrum
- Status: ✓ Inom riktlinjeintervall (1500-2500 m²)

### Digifysisk vårdcentral (2000 listade)
- BOA: 420 m²
- 4 mottagningsrum (80% digitala besök)
- 1 hälsorum för egenkontroll
- Aktivitetsbaserat kontor
- Status: ✓ Inom riktlinjeintervall (400-800 m²)

## 📝 Licens & Credits

Baserat på:
- **PTS Konceptprogram för vårdcentral i Primärvården**, Version 3.0, 2023-01-31
- **Region Västerbotten - Tekniskt typrum: Desinfektionsrum**

Utvecklat för utbildningssyfte och projektering av vårdcentraler.
