"""
Exempel på hur man använder kunskapsbasen för att dimensionera en vårdcentral
"""

from knowledge_base import KnowledgeBase, VardcentralConfig, RoomCategory, Zone
from typing import Dict, List
import json

class VardcentralDimensioner:
    """Dimensionerar en vårdcentral baserat på config och kunskapsbasen"""
    
    def __init__(self, kb: KnowledgeBase):
        self.kb = kb
        self.dimensioning_rules = self._create_dimensioning_rules()
    
    def _create_dimensioning_rules(self) -> Dict:
        """
        Skapar dimensioneringsregler baserade på PTS Konceptprogram
        
        Observera: Detta är förenklingar. I verkligheten måste man ta hänsyn till:
        - Lokala variationer i besöksmönster
        - Öppettider
        - Andel drop-in vs. bokade tider
        - Andel digitala besök
        - Teamorganisation
        - Etc.
        """
        return {
            # ENTRÉER
            "huvudentre": lambda config: 1,
            "infektionsentre": lambda config: 1,
            "ambulansentre": lambda config: 1 if config.har_jourmottagning else 0,
            "vantrum": lambda config: 1,  # Storleken beräknas separat baserat på flöde
            "kapprum": lambda config: 1,
            "halsorum": lambda config: 1 if config.digifysiskt_arbetssatt else 0,
            
            # RECEPTION
            "reception": lambda config: 1,
            "backoffice": lambda config: 1,
            
            # VÅRDUTRYMMEN
            # Enligt PTS: ca 1 mottagningsrum per 800-1000 listade
            # Vi använder 900 som medelvärde
            "mottagningsrum_allman": lambda config: max(
                round(config.antal_listade / 900),
                4  # Minimum för att kunna hantera basverksamhet
            ),
            
            "mottagningsrum_akut": lambda config: 1 if config.har_jourmottagning else 0,
            "mottagningsrum_infektion": lambda config: 1,
            "forrum_infektion": lambda config: 1,
            
            "mottagningsrum_operation": lambda config: (
                1 if config.antal_listade > 8000 else 0
            ),
            
            "mottagningsrum_gyn": lambda config: (
                1 if config.antal_listade > 10000 else 0
            ),
            
            "mottagningsrum_ogon_oron": lambda config: (
                1 if "ÖNH" in config.specialistmottagningar else 0
            ),
            
            "mottagningsrum_bvc": lambda config: (
                2 if config.har_bvc else 0
            ),
            
            "mottagningsrum_dsk": lambda config: (
                1 if config.antal_listade > 8000 else 0
            ),
            
            "samtalsrum": lambda config: max(
                round(config.antal_listade / 3000),
                2  # Minimum 2 för psykolog och kurator
            ),
            
            "multirum": lambda config: max(
                round(config.antal_listade / 5000),
                1  # Minimum 1
            ),
            
            # LAB
            "lab_analysrum": lambda config: 1,
            "provtagningsrum": lambda config: max(
                round(config.antal_listade / 8000),
                1
            ),
            "provtagningsrum_ekg": lambda config: 1,
            "vantrum_lab": lambda config: 1,
            
            # STÖDFUNKTIONER VÅRD
            # Enligt PTS: ca 1 desinfektionsrum per 8-10 mottagningsrum
            "desinfektionsrum": lambda config: max(
                round(config.antal_listade / 7200),  # Motsvarar ~8 mottagningsrum
                1
            ),
            
            "lakemedelsforrad": lambda config: 1,
            "forrad_vard": lambda config: 1,
            "forrad_sterilt": lambda config: 1,
            
            "narforrad": lambda config: (
                2 if config.antal_listade > 8000 else 1
            ),
            
            "wc_patient": lambda config: max(
                round(config.antal_listade / 4000),
                2
            ),
            
            "rwc_patient": lambda config: 1,
            "rwc_infektion": lambda config: 1,
            
            # STÖDFUNKTIONER PERSONAL
            "omkladning_personal": lambda config: (
                2 if config.antal_listade > 10000 else 1
            ),
            
            "wc_personal": lambda config: max(
                round(config.antal_listade / 5000),
                2
            ),
            
            "rwcd_personal": lambda config: 1,
            "avemballering": lambda config: 1,
            "miljorum": lambda config: 1,
            "stadcentral": lambda config: 1,
            
            # ADMINISTRATION
            # Beror på teamorganisation och arbetsformer
            # Här: förenklad modell baserad på antal listade
            "admin_arbetsrum_1_3_pers": lambda config: (
                0 if config.aktivitetsbaserat_kontor 
                else max(round(config.antal_listade / 2500), 3)
            ),
            
            "admin_fokusrum": lambda config: max(
                round(config.antal_listade / 4000),
                2
            ),
            
            "grupprum": lambda config: max(
                round(config.antal_listade / 3000),
                2
            ),
            
            "konferensrum": lambda config: 1,
        }
    
    def dimensionera(self, config: VardcentralConfig) -> Dict:
        """
        Dimensionera en vårdcentral baserat på config
        
        Returns:
            Dict med rumtyp-id som nyckel och antal som värde
        """
        result = {}
        
        for room_id, rule in self.dimensioning_rules.items():
            antal = rule(config)
            if antal > 0:
                result[room_id] = antal
        
        return result
    
    def berakna_total_area(self, dimensionering: Dict) -> float:
        """
        Beräkna total yta baserat på dimensionering
        
        Använder 'typical' area för varje rumtyp
        """
        total_area = 0
        area_breakdown = {}
        
        for room_id, antal in dimensionering.items():
            room = self.kb.get_room_type(room_id)
            if room and room.area_typical:
                area = room.area_typical * antal
                total_area += area
                area_breakdown[room_id] = {
                    "antal": antal,
                    "area_per_rum": room.area_typical,
                    "total_area": area,
                    "namn": room.namn
                }
        
        # Lägg till kommunikationsyta (korridorer, hissar etc)
        # Enligt PTS: ca 20-25% av LOA
        kommunikationsyta = total_area * 0.22
        
        return {
            "loa_sum": round(total_area, 1),
            "kommunikationsyta": round(kommunikationsyta, 1),
            "boa_sum": round(total_area + kommunikationsyta, 1),
            "area_breakdown": area_breakdown
        }
    
    def generera_rapport(self, config: VardcentralConfig) -> str:
        """Generera en läsbar rapport"""
        dimensionering = self.dimensionera(config)
        area_data = self.berakna_total_area(dimensionering)
        
        rapport = []
        rapport.append("=" * 70)
        rapport.append("DIMENSIONERINGSRAPPORT - VÅRDCENTRAL")
        rapport.append("=" * 70)
        rapport.append(f"\nIndata:")
        rapport.append(f"  Antal listade: {config.antal_listade:,}")
        rapport.append(f"  Drop-in: {'Ja' if config.har_drop_in else 'Nej'}")
        rapport.append(f"  Jourmottagning: {'Ja' if config.har_jourmottagning else 'Nej'}")
        rapport.append(f"  BVC: {'Ja' if config.har_bvc else 'Nej'}")
        rapport.append(f"  Digifysiskt arbetssätt: {'Ja' if config.digifysiskt_arbetssatt else 'Nej'}")
        
        # Gruppera per kategori
        rapport.append(f"\n{'RUM PER KATEGORI':-^70}")
        
        for category in RoomCategory:
            rooms_in_cat = []
            for room_id, antal in dimensionering.items():
                room = self.kb.get_room_type(room_id)
                if room and room.kategori == category:
                    rooms_in_cat.append((room, antal))
            
            if rooms_in_cat:
                rapport.append(f"\n{category.value}:")
                for room, antal in rooms_in_cat:
                    area_info = f"{room.area_typical}m²" if room.area_typical else "variabel"
                    rapport.append(f"  {antal:2}x {room.namn:40} ({area_info})")
        
        # Areasummering
        rapport.append(f"\n{'AREASUMMERING':-^70}")
        rapport.append(f"  LOA (lokalområde):          {area_data['loa_sum']:>8.1f} m²")
        rapport.append(f"  Kommunikationsyta (+22%):   {area_data['kommunikationsyta']:>8.1f} m²")
        rapport.append(f"  {'─' * 50}")
        rapport.append(f"  BOA (bruttoarea):           {area_data['boa_sum']:>8.1f} m²")
        
        # Nyckeltal
        yta_per_listad = area_data['boa_sum'] / config.antal_listade
        rapport.append(f"\n{'NYCKELTAL':-^70}")
        rapport.append(f"  Yta per listad:             {yta_per_listad:>8.3f} m²/patient")
        
        # Jämförelse med riktlinjer
        rapport.append(f"\n{'JÄMFÖRELSE MED RIKTLINJER':-^70}")
        if config.antal_listade < 5000:
            rapport.append("  Typ: Liten vårdcentral (0-5000 listade)")
            rapport.append("  Riktlinje: 400-800 m²")
        elif config.antal_listade < 12000:
            rapport.append("  Typ: Mellan vårdcentral (5000-12000 listade)")
            rapport.append("  Riktlinje: 800-1500 m²")
        else:
            rapport.append("  Typ: Stor vårdcentral (12000+ listade)")
            rapport.append("  Riktlinje: 1500-2500 m²")
        
        if area_data['boa_sum'] < 400:
            rapport.append("  Status: ⚠️  Under riktlinje - kontrollera dimensionering")
        elif area_data['boa_sum'] > 2500:
            rapport.append("  Status: ⚠️  Över riktlinje - överväg nedskärningar eller dubbelkolla")
        else:
            rapport.append("  Status: ✓ Inom riktlinjeintervall")
        
        rapport.append("\n" + "=" * 70)
        
        return "\n".join(rapport)


def exempel_liten_vardcentral():
    """Exempel: Liten vårdcentral på 3500 listade"""
    kb = KnowledgeBase()
    dimensioner = VardcentralDimensioner(kb)
    
    config = VardcentralConfig(
        antal_listade=3500,
        har_drop_in=True,
        har_jourmottagning=False,
        har_bvc=False,
        har_mvc=False,
        har_rehab=False,
        digifysiskt_arbetssatt=False,
        aktivitetsbaserat_kontor=False
    )
    
    print(dimensioner.generera_rapport(config))


def exempel_mellan_vardcentral():
    """Exempel: Mellanstor vårdcentral på 8500 listade"""
    kb = KnowledgeBase()
    dimensioner = VardcentralDimensioner(kb)
    
    config = VardcentralConfig(
        antal_listade=8500,
        har_drop_in=True,
        har_jourmottagning=False,
        har_bvc=True,
        har_mvc=False,
        har_rehab=False,
        digifysiskt_arbetssatt=False,
        specialistmottagningar=[],
        aktivitetsbaserat_kontor=False
    )
    
    print(dimensioner.generera_rapport(config))


def exempel_stor_vardcentral():
    """Exempel: Stor vårdcentral på 15000 listade"""
    kb = KnowledgeBase()
    dimensioner = VardcentralDimensioner(kb)
    
    config = VardcentralConfig(
        antal_listade=15000,
        har_drop_in=True,
        har_jourmottagning=True,
        har_bvc=True,
        har_mvc=False,
        har_rehab=True,
        digifysiskt_arbetssatt=False,
        specialistmottagningar=["ÖNH"],
        aktivitetsbaserat_kontor=False
    )
    
    print(dimensioner.generera_rapport(config))


def exempel_digifysisk_vardcentral():
    """Exempel: Digifysisk vårdcentral på 2000 listade"""
    kb = KnowledgeBase()
    dimensioner = VardcentralDimensioner(kb)
    
    config = VardcentralConfig(
        antal_listade=2000,
        har_drop_in=True,
        har_jourmottagning=False,
        har_bvc=False,
        har_mvc=False,
        har_rehab=False,
        digifysiskt_arbetssatt=True,  # 80% digitala besök
        aktivitetsbaserat_kontor=True
    )
    
    print(dimensioner.generera_rapport(config))


if __name__ == "__main__":
    print("\n")
    print("╔════════════════════════════════════════════════════════════════════╗")
    print("║           EXEMPEL 1: LITEN VÅRDCENTRAL (3500 listade)             ║")
    print("╚════════════════════════════════════════════════════════════════════╝")
    exempel_liten_vardcentral()
    
    print("\n\n")
    print("╔════════════════════════════════════════════════════════════════════╗")
    print("║          EXEMPEL 2: MELLAN VÅRDCENTRAL (8500 listade)             ║")
    print("╚════════════════════════════════════════════════════════════════════╝")
    exempel_mellan_vardcentral()
    
    print("\n\n")
    print("╔════════════════════════════════════════════════════════════════════╗")
    print("║           EXEMPEL 3: STOR VÅRDCENTRAL (15000 listade)             ║")
    print("╚════════════════════════════════════════════════════════════════════╝")
    exempel_stor_vardcentral()
    
    print("\n\n")
    print("╔════════════════════════════════════════════════════════════════════╗")
    print("║        EXEMPEL 4: DIGIFYSISK VÅRDCENTRAL (2000 listade)           ║")
    print("╚════════════════════════════════════════════════════════════════════╝")
    exempel_digifysisk_vardcentral()
