"""
Kunskapsbas för vårdcentralsplanering
Bygger på PTS Konceptprogram och Region Västerbottens tekniska typrum
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Set
from enum import Enum
import json

class RoomCategory(Enum):
    """Huvudkategorier för rum"""
    ENTRE = "Entré och välkomst"
    RECEPTION = "Reception"
    VARDMOTE = "Vårdutrymmen (patientmöten)"
    LAB = "Lab och provtagning"
    STODFUNKTION_VARD = "Stödfunktioner - vård"
    STODFUNKTION_PERSONAL = "Stödfunktioner - personal"
    ADMINISTRATION = "Administration"
    KONFERENS = "Konferens och grupprum"
    PERSONALRUM = "Personalrum"
    KOMMUNIKATION = "Kommunikation och teknik"

class Zone(Enum):
    """Zonindelning enligt konceptprogrammet"""
    ZON_1_PUBLIK = 1  # Publik yta
    ZON_2_PATIENT = 2  # Direkt patientarbete
    ZON_3_PERSONAL = 3  # Endast personal

class FlowType(Enum):
    """Olika flödestyper"""
    PATIENT_PLANERAD = "patient_planerad"
    PATIENT_OPLANERAD = "patient_oplanerad"
    PATIENT_INFEKTION = "patient_infektion"
    PERSONAL = "personal"
    GODS = "gods"
    AMBULANS = "ambulans"

@dataclass
class TechnicalRequirements:
    """Tekniska krav för ett rum"""
    # VVS
    spillvatten: bool = False
    spillvatten_dimension: Optional[str] = None  # "DN110", "DN75"
    kallvatten: bool = False
    varmvatten: bool = False
    edi_vatten: bool = False  # Avjoniserat vatten
    golvbrunn: bool = False
    
    # Ventilation
    min_luftflode: Optional[float] = None  # l/s,m²
    forcering_luftflode: Optional[float] = None
    franluftsdon: bool = False
    dragavbrott: bool = False  # För vissa maskiner
    
    # El
    elkraft_fast_anslutning: bool = False
    eluttag_kapslade: bool = False
    avsakning: Optional[str] = None  # "3x16A"
    jordfelsbrytare: bool = False
    strombrytare_vid_dorr: bool = False
    
    # Övrigt
    dagsljus_krav: bool = False
    brandlarm_special: bool = False  # Speciella krav pga ånga mm
    
    # Fritext för projektspecifika tillägg
    special_krav: List[str] = field(default_factory=list)

@dataclass
class RoomType:
    """Definierar en rumtyp med alla dess egenskaper"""
    id: str
    namn: str
    kategori: RoomCategory
    
    # Storlek
    area_min: Optional[float] = None  # m²
    area_typical: Optional[float] = None
    area_max: Optional[float] = None
    area_kommentar: Optional[str] = None
    
    # Zonindelning och säkerhet
    zon: Zone = Zone.ZON_2_PATIENT
    krav_direkt_entré_utifrån: bool = False
    krav_forrum: bool = False
    
    # Närhetskrav (rum-IDs som ska vara nära)
    adjacency_must: Set[str] = field(default_factory=set)  # Måste ligga nära
    adjacency_should: Set[str] = field(default_factory=set)  # Bör ligga nära
    adjacency_avoid: Set[str] = field(default_factory=set)  # Bör undvikas
    
    # Flöden som rummet är del av
    flows: Set[FlowType] = field(default_factory=set)
    
    # Tekniska krav
    tekniska_krav: TechnicalRequirements = field(default_factory=TechnicalRequirements)
    
    # Användning och flexibilitet
    kan_delas: bool = False  # Kan delas mellan verksamheter
    kan_samnyttjas: bool = False  # Kan användas för flera funktioner
    krav_fonsterlage: bool = False  # Måste ligga mot fasad
    
    # Rekommendationer och riktlinjer
    rekommendationer: List[str] = field(default_factory=list)
    
    # Källa för uppgifterna (spårbarhet)
    kallor: List[str] = field(default_factory=list)

@dataclass
class VardcentralConfig:
    """Konfiguration för en vårdcentral - input till genereringen"""
    antal_listade: int
    
    # Typ av vårdcentral
    har_drop_in: bool = True
    har_jourmottagning: bool = False
    har_bvc: bool = False
    har_mvc: bool = False
    har_rehab: bool = False
    digifysiskt_arbetssatt: bool = False
    
    # Särskilda funktioner
    mottagningshotell: bool = False
    specialistmottagningar: List[str] = field(default_factory=list)
    
    # Tomtförutsättningar
    antal_plan: int = 1
    placering_markplan: bool = True
    
    # Arbetsformer
    aktivitetsbaserat_kontor: bool = False
    teambaserat_arbetssatt: bool = False

class KnowledgeBase:
    """Huvudklass för kunskapsbasen"""
    
    def __init__(self):
        self.room_types: Dict[str, RoomType] = {}
        self.dimensioning_rules: Dict[str, callable] = {}
        self.design_guidelines: List[str] = []
        self._initialize_from_documents()
    
    def _initialize_from_documents(self):
        """Initialiserar kunskapsbasen från dokumenten"""
        self._add_entre_rum()
        self._add_reception()
        self._add_vardmotesrum()
        self._add_lab_provtagning()
        self._add_stodfunktioner_vard()
        self._add_stodfunktioner_personal()
        self._add_administration()
        self._add_design_guidelines()
    
    def _add_entre_rum(self):
        """Entréer och välkomstrum"""
        
        self.room_types["huvudentre"] = RoomType(
            id="huvudentre",
            namn="Huvudentré",
            kategori=RoomCategory.ENTRE,
            zon=Zone.ZON_1_PUBLIK,
            flows={FlowType.PATIENT_PLANERAD, FlowType.PATIENT_OPLANERAD},
            rekommendationer=[
                "Sittplats och väderskydd",
                "Minska risk för smitta genom ringklocka/porttelefon",
                "Välkomnande, lugn, tydlig och lätt att orientera sig i"
            ],
            kallor=["PTS Konceptprogram kap 3.3, kap 5.2"]
        )
        
        self.room_types["infektionsentre"] = RoomType(
            id="infektionsentre",
            namn="Infektionsentré",
            kategori=RoomCategory.ENTRE,
            zon=Zone.ZON_1_PUBLIK,
            krav_direkt_entré_utifrån=True,
            flows={FlowType.PATIENT_INFEKTION},
            adjacency_must={"mottagningsrum_infektion"},
            rekommendationer=[
                "Väderskyddad",
                "Ska ge direkt tillgång till mottagningsrum infektion",
                "Separerat flöde från övriga lokaler"
            ],
            kallor=["PTS Konceptprogram kap 5.1"]
        )
        
        self.room_types["ambulansentre"] = RoomType(
            id="ambulansentre",
            namn="Ambulansentré",
            kategori=RoomCategory.ENTRE,
            zon=Zone.ZON_2_PATIENT,
            krav_direkt_entré_utifrån=True,
            flows={FlowType.AMBULANS},
            adjacency_must={"mottagningsrum_akut"},
            rekommendationer=[
                "Väderskyddad",
                "I anslutning till mottagningsrum akut"
            ],
            kallor=["PTS Konceptprogram kap 3.3"]
        )
        
        self.room_types["vantrum"] = RoomType(
            id="vantrum",
            namn="Väntrum",
            kategori=RoomCategory.ENTRE,
            area_kommentar="Dimensioneras efter patientflöde och vaccinationer",
            zon=Zone.ZON_1_PUBLIK,
            adjacency_must={"reception"},
            rekommendationer=[
                "Avstånd till medpatienter enligt vårdhygienrekommendationer",
                "Separera drop-in från övriga väntande",
                "Plats för att sitta för sig själv",
                "Plats för barns väntan",
                "Välkomnande, lugnt, tydligt"
            ],
            kallor=["PTS Konceptprogram kap 3.3, kap 5.2"]
        )
        
        self.room_types["kapprum"] = RoomType(
            id="kapprum",
            namn="Kapprum",
            kategori=RoomCategory.ENTRE,
            zon=Zone.ZON_1_PUBLIK,
            adjacency_should={"vantrum", "wc_patient"},
            rekommendationer=["Kan användas som förrum till WC och RWC väntrum"],
            kallor=["PTS Konceptprogram kap 3.3"]
        )
        
        self.room_types["halsorum"] = RoomType(
            id="halsorum",
            namn="Hälsorum / Egenkontrollrum",
            kategori=RoomCategory.ENTRE,
            area_typical=4.0,
            zon=Zone.ZON_1_PUBLIK,
            adjacency_should={"huvudentre", "vantrum"},
            rekommendationer=[
                "Placeras i anslutning till huvudentré eller väntrum",
                "Patient kan själv mäta och rapportera hälsovärden"
            ],
            kallor=["PTS Konceptprogram kap 5.2"]
        )
    
    def _add_reception(self):
        """Reception"""
        
        self.room_types["reception"] = RoomType(
            id="reception",
            namn="Reception",
            kategori=RoomCategory.RECEPTION,
            area_typical=8.0,
            zon=Zone.ZON_1_PUBLIK,
            adjacency_must={"backoffice", "vantrum"},
            adjacency_should={"huvudentre"},
            krav_fonsterlage=False,
            rekommendationer=[
                "Möjliggör bemötande mellan personal, stående, sittande och barn",
                "God uppsikt mot entré och väntrum",
                "Direkt anslutning till backoffice för reträtt",
                "Omsorg avseende akustik, integritet och säkerhet"
            ],
            kallor=["PTS Konceptprogram kap 3.3, kap 5.2"]
        )
        
        self.room_types["backoffice"] = RoomType(
            id="backoffice",
            namn="Backoffice",
            kategori=RoomCategory.RECEPTION,
            area_typical=6.0,
            zon=Zone.ZON_3_PERSONAL,
            adjacency_must={"reception"},
            rekommendationer=[
                "Direkt anslutning till reception",
                "Ger ostörd arbetsplats och flyktväg vid hotfulla situationer"
            ],
            kallor=["PTS Konceptprogram kap 5.2"]
        )
    
    def _add_vardmotesrum(self):
        """Rum för fysiska vårdmöten"""
        
        # Generellt mottagningsrum
        self.room_types["mottagningsrum_allman"] = RoomType(
            id="mottagningsrum_allman",
            namn="Mottagningsrum allmän",
            kategori=RoomCategory.VARDMOTE,
            area_min=12.0,
            area_typical=14.0,
            area_max=16.0,
            zon=Zone.ZON_2_PATIENT,
            kan_samnyttjas=True,
            krav_fonsterlage=True,
            tekniska_krav=TechnicalRequirements(
                kallvatten=True,
                varmvatten=True,
                spillvatten=True,
                min_luftflode=1.0,
                forcering_luftflode=4.0,
                eluttag_kapslade=True,
                dagsljus_krav=True
            ),
            rekommendationer=[
                "Grundutrustning: tvättställ, brits, besöksstol, dokumentationsplats",
                "Flera funktioner kan ske i samma rum med mobil utrustning",
                "Generellt grundutförande för flexibilitet",
                "Brits ska vara nåbar från tre sidor (ej huvudände)"
            ],
            kallor=["PTS Konceptprogram kap 3.3, kap 5.3", "PTS Typrum"]
        )
        
        # Akutrum
        self.room_types["mottagningsrum_akut"] = RoomType(
            id="mottagningsrum_akut",
            namn="Mottagningsrum akut",
            kategori=RoomCategory.VARDMOTE,
            area_min=16.0,
            area_typical=18.0,
            area_max=20.0,
            zon=Zone.ZON_2_PATIENT,
            krav_fonsterlage=True,
            adjacency_must={"ambulansentre"},
            adjacency_should={"multirum"},
            flows={FlowType.AMBULANS, FlowType.PATIENT_OPLANERAD},
            tekniska_krav=TechnicalRequirements(
                kallvatten=True,
                varmvatten=True,
                spillvatten=True,
                spillvatten_dimension="DN110",
                min_luftflode=1.0,
                forcering_luftflode=4.0,
                eluttag_kapslade=True,
                elkraft_fast_anslutning=True,
                dagsljus_krav=True
            ),
            rekommendationer=[
                "Placeras i anslutning till ambulansentré",
                "Beakta olika utrustnings- och angöringsbehov",
                "Större utrymme för akut omhändertagande"
            ],
            kallor=["PTS Konceptprogram kap 3.3, kap 5.1"]
        )
        
        # Infektionsrum
        self.room_types["mottagningsrum_infektion"] = RoomType(
            id="mottagningsrum_infektion",
            namn="Mottagningsrum infektion",
            kategori=RoomCategory.VARDMOTE,
            area_typical=14.0,
            zon=Zone.ZON_2_PATIENT,
            krav_direkt_entré_utifrån=True,
            krav_forrum=True,
            krav_fonsterlage=True,
            adjacency_must={"infektionsentre", "forrum_infektion", "rwc_infektion"},
            flows={FlowType.PATIENT_INFEKTION},
            tekniska_krav=TechnicalRequirements(
                kallvatten=True,
                varmvatten=True,
                spillvatten=True,
                min_luftflode=1.0,
                forcering_luftflode=4.0,
                eluttag_kapslade=True,
                dagsljus_krav=True,
                special_krav=[
                    "Slussfunktion ventilation kan vara relevant om långt från sjukhus",
                    "Direkt ingång utifrån eller från separat infektionsentré"
                ]
            ),
            rekommendationer=[
                "Direkt ingång utifrån",
                "Förrum mellan rum och korridor",
                "Egen RWC i direkt anslutning",
                "Separerat från övriga lokaler"
            ],
            kallor=["PTS Konceptprogram kap 3.3, kap 5.1, kap 5.3"]
        )
        
        self.room_types["forrum_infektion"] = RoomType(
            id="forrum_infektion",
            namn="Förrum till mottagningsrum infektion",
            kategori=RoomCategory.VARDMOTE,
            area_typical=4.0,
            zon=Zone.ZON_2_PATIENT,
            adjacency_must={"mottagningsrum_infektion"},
            rekommendationer=[
                "Avskiljer mottagningsrum infektion från övriga lokaler",
                "Slussfunktion ventilation kan vara relevant"
            ],
            kallor=["PTS Konceptprogram kap 3.3"]
        )
        
        # Operationsrum (enklare)
        self.room_types["mottagningsrum_operation"] = RoomType(
            id="mottagningsrum_operation",
            namn="Mottagningsrum enklare operationer",
            kategori=RoomCategory.VARDMOTE,
            area_min=16.0,
            area_typical=18.0,
            area_max=20.0,
            zon=Zone.ZON_2_PATIENT,
            krav_fonsterlage=True,
            tekniska_krav=TechnicalRequirements(
                kallvatten=True,
                varmvatten=True,
                spillvatten=True,
                min_luftflode=1.0,
                forcering_luftflode=4.0,
                eluttag_kapslade=True,
                elkraft_fast_anslutning=True,
                dagsljus_krav=True,
                special_krav=["Teknisk nivå och hygienisk standard avgörs av vårdcentralens uppdrag"]
            ),
            rekommendationer=[
                "Större ytor för operationsutrustning",
                "Närhet till desinfektionsrum"
            ],
            kallor=["PTS Konceptprogram kap 3.3", "PTS Typrum"]
        )
        
        # Gyn/rektoskopi
        self.room_types["mottagningsrum_gyn"] = RoomType(
            id="mottagningsrum_gyn",
            namn="Mottagningsrum gyn/rektoskopi",
            kategori=RoomCategory.VARDMOTE,
            area_min=16.0,
            area_typical=18.0,
            area_max=20.0,
            zon=Zone.ZON_2_PATIENT,
            krav_fonsterlage=True,
            adjacency_must={"rwc_patient"},
            tekniska_krav=TechnicalRequirements(
                kallvatten=True,
                varmvatten=True,
                spillvatten=True,
                min_luftflode=1.0,
                forcering_luftflode=4.0,
                eluttag_kapslade=True,
                dagsljus_krav=True
            ),
            rekommendationer=["RWC i anslutning"],
            kallor=["PTS Konceptprogram kap 3.3", "PTS Typrum"]
        )
        
        # Övriga mottagningsrum
        for room_id, namn in [
            ("mottagningsrum_ogon_oron", "Mottagningsrum ögon/öron"),
            ("mottagningsrum_triage", "Mottagningsrum triage"),
            ("mottagningsrum_bvc", "Mottagningsrum BVC"),
            ("mottagningsrum_dsk", "Mottagningsrum DSK")
        ]:
            self.room_types[room_id] = RoomType(
                id=room_id,
                namn=namn,
                kategori=RoomCategory.VARDMOTE,
                area_min=12.0,
                area_typical=16.0,
                area_max=20.0,
                zon=Zone.ZON_2_PATIENT,
                krav_fonsterlage=True,
                kan_samnyttjas=True if "bvc" not in room_id else False,
                tekniska_krav=TechnicalRequirements(
                    kallvatten=True,
                    varmvatten=True,
                    spillvatten=True,
                    min_luftflode=1.0,
                    forcering_luftflode=4.0,
                    eluttag_kapslade=True,
                    dagsljus_krav=True
                ),
                kallor=["PTS Konceptprogram kap 3.3"]
            )
        
        # Samtalsrum
        self.room_types["samtalsrum"] = RoomType(
            id="samtalsrum",
            namn="Samtalsrum",
            kategori=RoomCategory.VARDMOTE,
            area_typical=12.0,
            zon=Zone.ZON_2_PATIENT,
            kan_samnyttjas=True,
            krav_fonsterlage=True,
            rekommendationer=[
                "Lugnt placerat",
                "Kan ha lika grundutförande som mottagningsrum allmän för flexibilitet"
            ],
            kallor=["PTS Konceptprogram kap 3.3"]
        )
        
        # Multirum (flexibelt behandlingsrum)
        self.room_types["multirum"] = RoomType(
            id="multirum",
            namn="Multirum / Behandlingsrum",
            kategori=RoomCategory.VARDMOTE,
            area_typical=20.0,
            zon=Zone.ZON_2_PATIENT,
            kan_samnyttjas=True,
            krav_fonsterlage=True,
            adjacency_should={"desinfektionsrum", "forrad_utrustning"},
            tekniska_krav=TechnicalRequirements(
                kallvatten=True,
                varmvatten=True,
                spillvatten=True,
                min_luftflode=1.0,
                forcering_luftflode=4.0,
                eluttag_kapslade=True,
                dagsljus_krav=True
            ),
            rekommendationer=[
                "Större rum för speciella undersökningar och behandlingar",
                "Utrustning rullas in från närliggande förråd",
                "Flexibelt användande ökar nyttjandegrad"
            ],
            kallor=["PTS Konceptprogram kap 5.3"]
        )
    
    def _add_lab_provtagning(self):
        """Lab och provtagning"""
        
        self.room_types["lab_analysrum"] = RoomType(
            id="lab_analysrum",
            namn="Lab (analysrum)",
            kategori=RoomCategory.LAB,
            area_typical=15.0,
            zon=Zone.ZON_2_PATIENT,
            adjacency_must={"vantrum_lab", "provtagningsrum"},
            adjacency_should={"huvudentre"},
            tekniska_krav=TechnicalRequirements(
                kallvatten=True,
                varmvatten=True,
                spillvatten=True,
                spillvatten_dimension="DN75",
                min_luftflode=2.0,
                eluttag_kapslade=True,
                special_krav=["Undvik söderläge för jämn rumstemperatur"]
            ),
            rekommendationer=[
                "Placeras nära väntrum",
                "Plats för prover för transport (in/ut utan att gå genom labbet)",
                "Närhet till entré underlättar för provtagande patienter"
            ],
            kallor=["PTS Konceptprogram kap 3.3"]
        )
        
        self.room_types["provtagningsrum"] = RoomType(
            id="provtagningsrum",
            namn="Provtagningsrum",
            kategori=RoomCategory.LAB,
            area_typical=8.0,
            zon=Zone.ZON_2_PATIENT,
            adjacency_must={"lab_analysrum"},
            adjacency_should={"vantrum_lab"},
            tekniska_krav=TechnicalRequirements(
                kallvatten=True,
                spillvatten=True,
                spillvatten_dimension="DN75",
                eluttag_kapslade=True
            ),
            rekommendationer=[
                "Separat rum i direkt anslutning till lab",
                "Fördel med direkt ingång från väntplats för patient",
                "Ingång för personal från lab-sidan"
            ],
            kallor=["PTS Konceptprogram kap 3.3"]
        )
        
        self.room_types["provtagningsrum_ekg"] = RoomType(
            id="provtagningsrum_ekg",
            namn="Provtagningsrum EKG",
            kategori=RoomCategory.LAB,
            area_typical=12.0,
            zon=Zone.ZON_2_PATIENT,
            adjacency_should={"lab_analysrum"},
            kan_samnyttjas=True,
            tekniska_krav=TechnicalRequirements(
                eluttag_kapslade=True,
                elkraft_fast_anslutning=True
            ),
            rekommendationer=[
                "Separat rum i anslutning till lab",
                "Plats för brits",
                "Kan användas som större provtagningsrum vid behov"
            ],
            kallor=["PTS Konceptprogram kap 3.3"]
        )
        
        self.room_types["vantrum_lab"] = RoomType(
            id="vantrum_lab",
            namn="Väntrum Lab",
            kategori=RoomCategory.LAB,
            area_typical=8.0,
            zon=Zone.ZON_1_PUBLIK,
            adjacency_must={"lab_analysrum"},
            rekommendationer=[
                "Med fördel skilt från drop-in-flöde",
                "Avstånd till medpatienter enligt vårdhygienrekommendationer"
            ],
            kallor=["PTS Konceptprogram kap 3.3"]
        )
    
    def _add_stodfunktioner_vard(self):
        """Stödfunktioner för vård"""
        
        # Desinfektionsrum (från tekniskt typrum)
        self.room_types["desinfektionsrum"] = RoomType(
            id="desinfektionsrum",
            namn="Desinfektionsrum",
            kategori=RoomCategory.STODFUNKTION_VARD,
            area_min=8.0,
            area_typical=12.0,
            zon=Zone.ZON_3_PERSONAL,
            adjacency_should={"mottagningsrum_allman", "multirum"},
            tekniska_krav=TechnicalRequirements(
                kallvatten=True,
                varmvatten=True,
                spillvatten=True,
                spillvatten_dimension="DN110",  # För spoldesinfektor
                golvbrunn=True,
                min_luftflode=1.0,
                forcering_luftflode=4.0,
                elkraft_fast_anslutning=True,
                avsakning="3x16A",
                jordfelsbrytare=True,
                strombrytare_vid_dorr=True,
                brandlarm_special=True,  # Pga ånga
                special_krav=[
                    "Spoldesinfektor ska vara vägghängd",
                    "Minst 200mm avstånd till fast vägg/skåp",
                    "Minst 50mm vid öppna bänkar",
                    "Rummet planeras för oren och ren sida",
                    "Avsättning spoldesinfektor ska sticka ut minst 70mm från vägg"
                ]
            ),
            rekommendationer=[
                "Placeras utan fönster om möjligt",
                "Central placering för att minimera avstånd",
                "Utrustning ska kunna bytas ut utan stora förändringar",
                "Vid renovering får avsättningar i golv göras"
            ],
            kallor=[
                "Tekniskt typrum - Desinfektionsrum",
                "PTS Konceptprogram kap 3.3"
            ]
        )
        
        self.room_types["lakemedelsforrad"] = RoomType(
            id="lakemedelsforrad",
            namn="Läkemedelsförråd",
            kategori=RoomCategory.STODFUNKTION_VARD,
            area_typical=6.0,
            zon=Zone.ZON_3_PERSONAL,
            rekommendationer=["Placeras utan fönster om möjligt"],
            kallor=["PTS Konceptprogram kap 3.3"]
        )
        
        self.room_types["forrad_vard"] = RoomType(
            id="forrad_vard",
            namn="Förråd förbrukningsmaterial",
            kategori=RoomCategory.STODFUNKTION_VARD,
            area_typical=8.0,
            zon=Zone.ZON_3_PERSONAL,
            adjacency_should={"multirum"},
            rekommendationer=["För förbrukningsmaterial och utrustning"],
            kallor=["PTS Konceptprogram kap 3.3"]
        )
        
        self.room_types["forrad_sterilt"] = RoomType(
            id="forrad_sterilt",
            namn="Förvaring sterilt och höggradigt rent gods",
            kategori=RoomCategory.STODFUNKTION_VARD,
            area_typical=4.0,
            zon=Zone.ZON_3_PERSONAL,
            rekommendationer=[
                "Sluten förvaring i skåp eller sluten vagn",
                "Sterilt och höggradigt rent gods kan förvaras på samma ställe, men åtskilt"
            ],
            kallor=["PTS Konceptprogram kap 3.3"]
        )
        
        self.room_types["narforrad"] = RoomType(
            id="narforrad",
            namn="Närförråd",
            kategori=RoomCategory.STODFUNKTION_VARD,
            area_typical=3.0,
            zon=Zone.ZON_2_PATIENT,
            adjacency_must={"mottagningsrum_allman"},
            rekommendationer=[
                "Vid behov för att minska avstånd till material",
                "Sluten förvaring i rum, skåpnisch i korridor eller sluten vagn"
            ],
            kallor=["PTS Konceptprogram kap 3.3"]
        )
        
        # Toaletter för patienter
        self.room_types["wc_patient"] = RoomType(
            id="wc_patient",
            namn="WC patient väntrum",
            kategori=RoomCategory.STODFUNKTION_VARD,
            area_typical=4.0,
            zon=Zone.ZON_1_PUBLIK,
            adjacency_should={"vantrum"},
            tekniska_krav=TechnicalRequirements(
                kallvatten=True,
                spillvatten=True,
                spillvatten_dimension="DN110",
                golvbrunn=True
            ),
            kallor=["PTS Konceptprogram kap 3.3"]
        )
        
        self.room_types["rwc_patient"] = RoomType(
            id="rwc_patient",
            namn="RWC patient väntrum",
            kategori=RoomCategory.STODFUNKTION_VARD,
            area_typical=6.0,
            zon=Zone.ZON_1_PUBLIK,
            adjacency_should={"vantrum"},
            tekniska_krav=TechnicalRequirements(
                kallvatten=True,
                spillvatten=True,
                spillvatten_dimension="DN110",
                golvbrunn=True
            ),
            rekommendationer=["Dörr riktas mot neutralt utrymme vid hjälpsituation"],
            kallor=["PTS Konceptprogram kap 3.3"]
        )
        
        self.room_types["rwc_infektion"] = RoomType(
            id="rwc_infektion",
            namn="RWC infektion",
            kategori=RoomCategory.STODFUNKTION_VARD,
            area_typical=6.0,
            zon=Zone.ZON_2_PATIENT,
            adjacency_must={"mottagningsrum_infektion"},
            tekniska_krav=TechnicalRequirements(
                kallvatten=True,
                spillvatten=True,
                spillvatten_dimension="DN110",
                golvbrunn=True,
                special_krav=["Spoldesinfektor kan installeras för att undvika flöde av infekterat gods"]
            ),
            rekommendationer=["I direkt anslutning till mottagningsrum infektion"],
            kallor=["PTS Konceptprogram kap 3.3, kap 5.3"]
        )
    
    def _add_stodfunktioner_personal(self):
        """Stödfunktioner för personal"""
        
        self.room_types["omkladning_personal"] = RoomType(
            id="omkladning_personal",
            namn="Omklädningsrum personal",
            kategori=RoomCategory.STODFUNKTION_PERSONAL,
            area_typical=15.0,
            zon=Zone.ZON_3_PERSONAL,
            adjacency_should={"personalentre"},
            kan_delas=True,
            tekniska_krav=TechnicalRequirements(
                dagsljus_krav=False
            ),
            rekommendationer=["Kan delas mellan verksamheter"],
            kallor=["PTS Konceptprogram kap 3.3"]
        )
        
        self.room_types["wc_personal"] = RoomType(
            id="wc_personal",
            namn="WC personal",
            kategori=RoomCategory.STODFUNKTION_PERSONAL,
            area_typical=4.0,
            zon=Zone.ZON_3_PERSONAL,
            tekniska_krav=TechnicalRequirements(
                kallvatten=True,
                spillvatten=True,
                spillvatten_dimension="DN110",
                golvbrunn=True
            ),
            kallor=["PTS Konceptprogram kap 3.3"]
        )
        
        self.room_types["rwcd_personal"] = RoomType(
            id="rwcd_personal",
            namn="RWC/D personal",
            kategori=RoomCategory.STODFUNKTION_PERSONAL,
            area_typical=6.0,
            zon=Zone.ZON_3_PERSONAL,
            tekniska_krav=TechnicalRequirements(
                kallvatten=True,
                varmvatten=True,
                spillvatten=True,
                spillvatten_dimension="DN110",
                golvbrunn=True
            ),
            rekommendationer=["Ska kunna nås neutralt"],
            kallor=["PTS Konceptprogram kap 3.3"]
        )
        
        self.room_types["avemballering"] = RoomType(
            id="avemballering",
            namn="Avemballering",
            kategori=RoomCategory.STODFUNKTION_PERSONAL,
            area_typical=8.0,
            zon=Zone.ZON_3_PERSONAL,
            adjacency_must={"godsentre"},
            flows={FlowType.GODS},
            rekommendationer=[
                "Avskilt från vårdverksamhet",
                "Direkt anslutning till personal/godsentré",
                "Beakta behov av plats för vagnar"
            ],
            kallor=["PTS Konceptprogram kap 3.3"]
        )
        
        self.room_types["miljoruml"] = RoomType(
            id="miljorum",
            namn="Miljörum",
            kategori=RoomCategory.STODFUNKTION_PERSONAL,
            area_typical=6.0,
            zon=Zone.ZON_3_PERSONAL,
            adjacency_should={"godsentre"},
            rekommendationer=[
                "Åtkomst in- och utifrån rekommenderas",
                "För uppsamling och hämtning"
            ],
            kallor=["PTS Konceptprogram kap 3.3"]
        )
        
        self.room_types["stadcentral"] = RoomType(
            id="stadcentral",
            namn="Städcentral",
            kategori=RoomCategory.STODFUNKTION_PERSONAL,
            area_typical=8.0,
            zon=Zone.ZON_3_PERSONAL,
            kan_delas=True,
            tekniska_krav=TechnicalRequirements(
                kallvatten=True,
                spillvatten=True,
                golvbrunn=True
            ),
            rekommendationer=["Kan delas mellan flera enheter"],
            kallor=["PTS Konceptprogram kap 3.3"]
        )
    
    def _add_administration(self):
        """Administrativa lokaler"""
        
        self.room_types["admin_arbetsrum_1_3_pers"] = RoomType(
            id="admin_arbetsrum_1_3_pers",
            namn="Administrativt arbetsrum 1-3 personer",
            kategori=RoomCategory.ADMINISTRATION,
            area_typical=12.0,
            zon=Zone.ZON_3_PERSONAL,
            krav_fonsterlage=True,
            tekniska_krav=TechnicalRequirements(
                dagsljus_krav=True,
                eluttag_kapslade=True
            ),
            rekommendationer=[
                "För stadigvarande arbetsplatser under längre tid under dagen",
                "Behöver dagsljus och placering mot fasad",
                "Skyddas från störningar i form av ljud och spring"
            ],
            kallor=["PTS Konceptprogram kap 3.3, kap 5.4"]
        )
        
        self.room_types["admin_fokusrum"] = RoomType(
            id="admin_fokusrum",
            namn="Rum för ostört arbete/telefonsamtal",
            kategori=RoomCategory.ADMINISTRATION,
            area_typical=6.0,
            zon=Zone.ZON_3_PERSONAL,
            adjacency_should={"admin_arbetsrum_1_3_pers"},
            tekniska_krav=TechnicalRequirements(
                eluttag_kapslade=True
            ),
            rekommendationer=[
                "För fokuserat arbete, diktering, telefonsamtal, videosamtal",
                "Kompletterar större administrativa rum",
                "Skyddas från störningar"
            ],
            kallor=["PTS Konceptprogram kap 5.4"]
        )
        
        self.room_types["grupprum"] = RoomType(
            id="grupprum",
            namn="Grupprum",
            kategori=RoomCategory.KONFERENS,
            area_typical=15.0,
            zon=Zone.ZON_3_PERSONAL,
            kan_samnyttjas=True,
            kan_delas=True,
            tekniska_krav=TechnicalRequirements(
                eluttag_kapslade=True
            ),
            rekommendationer=[
                "För möten mellan två och upp till ca 10 personer",
                "Storleken ska säkerställa att teammöten kan ske utan trängsel",
                "Kan även användas för ostört arbete"
            ],
            kallor=["PTS Konceptprogram kap 3.3"]
        )
        
        self.room_types["konferensrum"] = RoomType(
            id="konferensrum",
            namn="Konferensrum",
            kategori=RoomCategory.KONFERENS,
            area_typical=25.0,
            zon=Zone.ZON_3_PERSONAL,
            kan_delas=True,
            adjacency_should={"huvudentre"},
            tekniska_krav=TechnicalRequirements(
                eluttag_kapslade=True
            ),
            rekommendationer=[
                "För arbetsplatsträffar och möten med besökare",
                "Placering nära entré förenklar för externa besökare",
                "Kan delas med andra verksamheter"
            ],
            kallor=["PTS Konceptprogram kap 3.3, kap 5.5"]
        )
    
    def _add_design_guidelines(self):
        """Lägg till designriktlinjer från konceptprogrammet"""
        
        self.design_guidelines = [
            # Zonindelning och säkerhet
            "Zonindelning: Zon 1 (Publik), Zon 2 (Direkt patientarbete), Zon 3 (Personal)",
            "Zonerna skiljs åt med dörrar och passagesystem",
            "Separation av patient- och personalflöden för säkerhet och hygien",
            
            # Flöden
            "Separera planerade och oplanerade patientflöden",
            "Infektionsflöde helt separerat med egen entré",
            "Ambulansflöde direkt till akutrum",
            "Godsflöde avskilt från vårdverksamhet",
            
            # Flexibilitet
            "Generella rum med standardmått ökar flexibilitet",
            "Mottagningsrum kan användas för flera funktioner",
            "Utrustning på vagnar istället för fast installation där möjligt",
            "Närförråd möjliggör flexibel användning av rum",
            
            # Hygien och säkerhet
            "Endast dokumentation i direkt samband med patientbesök i mottagningsrum",
            "Övrigt administrativt arbete i separata lokaler (BOV-krav)",
            "Minsta avstånd mellan patienter i väntrum enligt vårdhygienrekommendationer",
            "Spoldesinfektorer ska vara vägghängda för städning",
            
            # Arbetsmiljö
            "Närhet mellan kollegor och funktioner som används ofta",
            "Korta avstånd mellan triagering, mottagningsrum och stödfunktioner",
            "Administrativa lokaler behöver både samarbetsytor och ostörda rum",
            "Stadigvarande arbetsplatser kräver dagsljus och fasadplacering",
            
            # Patientupplevelse
            "Välkomnande, lugn och tydlig entré",
            "God orientering och vägledning",
            "Olika typer av väntplatser (ensam, familj, barn)",
            "Möjlighet att separera infektionskänsliga patienter",
            
            # Effektivitet
            "Centralt placerade stödfunktioner minimerar gångavstånd",
            "Lab och provtagning nära entré",
            "Reception med god uppsikt och närhet till backoffice",
            "Samnyttjande av funktioner ökar nyttjandegrad",
            
            # Framtidssäkring
            "Planera för att kunna byta utrustning utan stora ombyggnader",
            "Förstärkningar bakom maskiner för framtida utbyte",
            "Möjlighet att sektionera delar av vårdcentralen",
            "Generella mått möjliggör förändrad användning över tid",
            
            # Digitalisering
            "Rum för digitala vårdmöten och tvärprofessionellt samarbete",
            "Möjlighet för videosamtal och konsultation med specialister",
            "Flexibla arbetsplatser med dockningsstationer"
        ]
    
    def add_room_type(self, room: RoomType):
        """Lägg till ny rumtyp (för framtida utökningar)"""
        self.room_types[room.id] = room
    
    def add_dimensioning_rule(self, name: str, rule_function: callable):
        """Lägg till dimensioneringsregel (för framtida utökningar)"""
        self.dimensioning_rules[name] = rule_function
    
    def get_room_type(self, room_id: str) -> Optional[RoomType]:
        """Hämta en rumtyp"""
        return self.room_types.get(room_id)
    
    def get_rooms_by_category(self, category: RoomCategory) -> List[RoomType]:
        """Hämta alla rum i en kategori"""
        return [room for room in self.room_types.values() if room.kategori == category]
    
    def get_rooms_by_zone(self, zone: Zone) -> List[RoomType]:
        """Hämta alla rum i en zon"""
        return [room for room in self.room_types.values() if room.zon == zone]
    
    def export_to_json(self, filepath: str):
        """Exportera kunskapsbasen till JSON"""
        data = {
            "room_types": {
                room_id: self._room_to_dict(room) 
                for room_id, room in self.room_types.items()
            },
            "design_guidelines": self.design_guidelines
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    
    def _room_to_dict(self, room: RoomType) -> dict:
        """Konvertera RoomType till dictionary för JSON-export"""
        return {
            "id": room.id,
            "namn": room.namn,
            "kategori": room.kategori.value,
            "area_min": room.area_min,
            "area_typical": room.area_typical,
            "area_max": room.area_max,
            "area_kommentar": room.area_kommentar,
            "zon": room.zon.value,
            "krav_direkt_entré_utifrån": room.krav_direkt_entré_utifrån,
            "krav_forrum": room.krav_forrum,
            "adjacency_must": list(room.adjacency_must),
            "adjacency_should": list(room.adjacency_should),
            "adjacency_avoid": list(room.adjacency_avoid),
            "flows": [f.value for f in room.flows],
            "tekniska_krav": {
                "spillvatten": room.tekniska_krav.spillvatten,
                "spillvatten_dimension": room.tekniska_krav.spillvatten_dimension,
                "kallvatten": room.tekniska_krav.kallvatten,
                "varmvatten": room.tekniska_krav.varmvatten,
                "min_luftflode": room.tekniska_krav.min_luftflode,
                "forcering_luftflode": room.tekniska_krav.forcering_luftflode,
                "elkraft_fast_anslutning": room.tekniska_krav.elkraft_fast_anslutning,
                "dagsljus_krav": room.tekniska_krav.dagsljus_krav,
                "special_krav": room.tekniska_krav.special_krav
            },
            "kan_delas": room.kan_delas,
            "kan_samnyttjas": room.kan_samnyttjas,
            "krav_fonsterlage": room.krav_fonsterlage,
            "rekommendationer": room.rekommendationer,
            "kallor": room.kallor
        }
    
    def get_statistics(self) -> dict:
        """Få statistik om kunskapsbasen"""
        return {
            "totalt_antal_rumtyper": len(self.room_types),
            "rum_per_kategori": {
                cat.value: len(self.get_rooms_by_category(cat))
                for cat in RoomCategory
            },
            "rum_per_zon": {
                f"Zon {zone.value}": len(self.get_rooms_by_zone(zone))
                for zone in Zone
            },
            "antal_designriktlinjer": len(self.design_guidelines)
        }


if __name__ == "__main__":
    # Skapa kunskapsbasen
    kb = KnowledgeBase()
    
    # Visa statistik
    stats = kb.get_statistics()
    print("=== KUNSKAPSBASSTATISTIK ===")
    print(f"\nTotalt antal rumtyper: {stats['totalt_antal_rumtyper']}")
    print("\nRum per kategori:")
    for cat, count in stats['rum_per_kategori'].items():
        print(f"  {cat}: {count}")
    print("\nRum per zon:")
    for zone, count in stats['rum_per_zon'].items():
        print(f"  {zone}: {count}")
    print(f"\nAntal designriktlinjer: {stats['antal_designriktlinjer']}")
    
    # Exportera till JSON
    kb.export_to_json("/home/claude/vardcentral_kunskapsbas/knowledge_base.json")
    print("\n✓ Kunskapsbas exporterad till knowledge_base.json")
    
    # Visa exempel på ett rum
    print("\n=== EXEMPEL: DESINFEKTIONSRUM ===")
    desinf = kb.get_room_type("desinfektionsrum")
    if desinf:
        print(f"Namn: {desinf.namn}")
        print(f"Kategori: {desinf.kategori.value}")
        print(f"Zon: Zon {desinf.zon.value}")
        print(f"Typisk area: {desinf.area_typical} m²")
        print(f"Tekniska krav - Spillvatten: {desinf.tekniska_krav.spillvatten_dimension}")
        print(f"Källor: {', '.join(desinf.kallor)}")
        print(f"\nRekommendationer:")
        for rec in desinf.rekommendationer[:3]:
            print(f"  • {rec}")
