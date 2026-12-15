# Correcties aan bestaande registerelementen, als SPARQL Update.
#
# s01 voert dit bestand uit na het laden van het register en van voorstellen/*.ttl. Elke correctie
# krijgt een kopregel met datum en reden. Bij publicatie (s07) komen de gecorrigeerde triples in de
# registerrepo's. Een correctie die niets meer raakt (bv. omdat het register intussen aangepast is),
# meldt s01 als waarschuwing.

PREFIX csor: <https://data.omgeving.vlaanderen.be/ns/csor#>
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
PREFIX kwa:  <https://data.omgeving.vlaanderen.be/id/concept/csor/kwantificeerbaaraspect/>
PREFIX pas:  <https://data.omgeving.vlaanderen.be/id/concept/csor/parameteraspect/>
PREFIX e:    <https://data.omgeving.vlaanderen.be/id/concept/csor/eenheid/>
PREFIX var:  <https://data.omgeving.vlaanderen.be/id/concept/csor/variabele/>
PREFIX par:  <https://data.omgeving.vlaanderen.be/id/concept/csor/parameter/>
PREFIX owl:  <http://www.w3.org/2002/07/owl#>
PREFIX swb:  <https://data.omgeving.vlaanderen.be/id/concept/csor/soortwaardebepaling/>
PREFIX dr:   <https://data.omgeving.vlaanderen.be/id/concept/csor/drager/>
PREFIX xsd:  <http://www.w3.org/2001/XMLSchema#>
PREFIX dcterms: <http://purl.org/dc/terms/>

# 2026-12-11 Windsnelheid vectorieel (P_2681, PAS_4424) en scalair (P_3107, PAS_5109):
# aspect KWA_22 'neerslag' vervangen door KWA_148 'snelheid'; het label volgt het aspect.
DELETE { ?pa csor:heeftAspect kwa:KWA_22 ; skos:prefLabel ?oud }
INSERT { ?pa csor:heeftAspect kwa:KWA_148 ; skos:prefLabel ?nieuw }
WHERE {
  VALUES ?pa { pas:PAS_4424 pas:PAS_5109 }
  ?pa csor:heeftAspect kwa:KWA_22 ; skos:prefLabel ?oud .
  FILTER(STRENDS(STR(?oud), ": neerslag"))
  BIND(STRLANG(CONCAT(SUBSTR(STR(?oud), 1, STRLEN(STR(?oud)) - 8), "snelheid"), LANG(?oud)) AS ?nieuw)
}

# 2026-12-11 KWA_22 'neerslag': eenheid E_214 m/s schrappen (beide richtingen). m/s hoorde bij
# windsnelheid, dat nu KWA_148 'snelheid' gebruikt; voor neerslag blijft E_77 mm/d.
DELETE { kwa:KWA_22 csor:toepasbareEenheid e:E_214 . e:E_214 csor:heeftKwantificeerbaarAspect kwa:KWA_22 }
WHERE  { }

# 2026-12-14 V_1750 'Zuurtegraad' (symbool H+) is het waterstofion: label aanpassen. Variabele bij
# het aspect pH (KWA_149, voorstel) en bij de vrije zuurtegraad van neerslag (equivalent concentratie).
DELETE { var:V_1750 skos:prefLabel "Zuurtegraad"@nl }
INSERT { var:V_1750 skos:prefLabel "Waterstofion"@nl ; skos:altLabel "Zuurtegraad"@nl }
WHERE  { var:V_1750 skos:prefLabel "Zuurtegraad"@nl }

# 2026-12-14 pH: de oorzaak wegnemen. De parameters met V_786 pH als variabele krijgen het
# waterstofion V_1750 als variabele (pH van water = waterstofion + drager water + aspect pH).
# P_4562 'pH in lucht' blijft open (pH van lucht?).
DELETE { ?p csor:heeftVariabele var:V_786 }
INSERT { ?p csor:heeftVariabele var:V_1750 }
WHERE  { VALUES ?p { par:P_1204 par:P_1205 par:P_2024 par:P_3179 par:P_4563 } ?p csor:heeftVariabele var:V_786 }

# 2026-12-14 pH: de parameteraspecten met aspect KWA_15 'geen' krijgen het aspect pH (KWA_149,
# voorstel); het label volgt het aspect.
DELETE { ?pa csor:heeftAspect kwa:KWA_15 ; skos:prefLabel ?oud }
INSERT { ?pa csor:heeftAspect kwa:KWA_149 ; skos:prefLabel ?nieuw }
WHERE {
  VALUES ?pa { pas:PAS_2117 pas:PAS_2118 pas:PAS_3453 pas:PAS_5265 pas:PAS_5939 }
  ?pa csor:heeftAspect kwa:KWA_15 ; skos:prefLabel ?oud .
  FILTER(STRENDS(STR(?oud), ": geen"))
  BIND(STRLANG(CONCAT(SUBSTR(STR(?oud), 1, STRLEN(STR(?oud)) - 4), "pH"), LANG(?oud)) AS ?nieuw)
}

# 2026-12-14 Temperatuur van water: de oorzaak wegnemen. P_1200 'Temperatuur in water' krijgt de
# medium water (V_2247, voorstel; eerst V_2244 zuiver water, herzien dezelfde dag) als variabele in plaats van V_785 Temperatuur; het aspect blijft
# temperatuur (PAS_2113, KWA_13). P_1201 (vaste deel van de aarde) en P_3069 (lucht) blijven open.
DELETE { par:P_1200 csor:heeftVariabele var:V_785 }
INSERT { par:P_1200 csor:heeftVariabele var:V_2247 }
WHERE  { par:P_1200 csor:heeftVariabele var:V_785 }

# 2026-12-14 P_3910 'Zuurtegraad in water' is dubbel met P_1204 'pH in water' (beslist door de
# gebruiker): beide zijn waterstofion (V_1750) + drager water + standaard. P_1204 blijft, onder de
# naam 'pH in water'; P_3910 wordt verouderd en vervangen door P_1204, zoals het register dat doet
# (owl:deprecated, csor:geldigTot, dcterms:valid, dcterms:isReplacedBy). Het blijft gepubliceerd.
DELETE { par:P_3910 owl:deprecated false }
INSERT { par:P_3910 owl:deprecated true ; csor:geldigTot "2026-12-14"^^xsd:date ;
         dcterms:valid "2026-12-14"^^xsd:date ; dcterms:isReplacedBy par:P_1204 .
         par:P_1204 skos:altLabel "Zuurtegraad"@nl }
WHERE  { par:P_3910 owl:deprecated false }

# 2026-12-14 PAS_5330 'H+ (standaard in water): geen', het parameteraspect van P_3910: verouderd en
# vervangen door PAS_2117 'pH (standaard in water): pH'. Het aspect KWA_15 'geen' wordt KWA_149 pH,
# zodat het verouderde element niet naar een te verwijderen concept verwijst.
DELETE { pas:PAS_5330 owl:deprecated false ; csor:heeftAspect kwa:KWA_15 ; skos:prefLabel ?oud }
INSERT { pas:PAS_5330 owl:deprecated true ; csor:geldigTot "2026-12-14"^^xsd:date ;
         dcterms:valid "2026-12-14"^^xsd:date ; dcterms:isReplacedBy pas:PAS_2117 ;
         csor:heeftAspect kwa:KWA_149 ; skos:prefLabel ?nieuw }
WHERE {
  pas:PAS_5330 owl:deprecated false ; csor:heeftAspect kwa:KWA_15 ; skos:prefLabel ?oud .
  FILTER(STRENDS(STR(?oud), ": geen"))
  BIND(STRLANG(CONCAT(SUBSTR(STR(?oud), 1, STRLEN(STR(?oud)) - 4), "pH"), LANG(?oud)) AS ?nieuw)
}

# 2026-12-14 PAS_4463 'H+ (standaard in wet-only depositie (prec)): geen', het parameteraspect van
# P_2706 Zuurtegraad in wet-only depositie: het aspect is pH (gebruiker). KWA_15 'geen' wordt KWA_149 pH.
DELETE { pas:PAS_4463 csor:heeftAspect kwa:KWA_15 ; skos:prefLabel ?oud }
INSERT { pas:PAS_4463 csor:heeftAspect kwa:KWA_149 ; skos:prefLabel ?nieuw }
WHERE {
  pas:PAS_4463 csor:heeftAspect kwa:KWA_15 ; skos:prefLabel ?oud .
  FILTER(STRENDS(STR(?oud), ": geen"))
  BIND(STRLANG(CONCAT(SUBSTR(STR(?oud), 1, STRLEN(STR(?oud)) - 4), "pH"), LANG(?oud)) AS ?nieuw)
}

# 2026-12-14 Temperatuur van de bodem en van de lucht (keuze a, gebruiker): de variabele is het
# materiaal zelf. P_1201 krijgt V_2245 'Vaste deel van de aarde', P_3069 krijgt V_2246 'Lucht'
# (beide voorstel) in plaats van V_785 Temperatuur. Daarmee verwijst geen parameter nog naar V_785.
DELETE { ?p csor:heeftVariabele var:V_785 }
INSERT { ?p csor:heeftVariabele ?nieuw }
WHERE  { VALUES (?p ?nieuw) { (par:P_1201 var:V_2245) (par:P_3069 var:V_2246) } ?p csor:heeftVariabele var:V_785 }

# 2026-12-14 Geleidbaarheid (gebruiker): het medium is de variabele. De parameters met V_860
# Geleidbaarheid (25°C) krijgen het medium: water V_2247 (P_1317, P_2025), vaste deel van de aarde
# V_2245 (P_1318), regen V_2248 (P_2646). Het aspect blijft geleidbaarheid (KWA_14). De
# referentietemperatuur 25°C is nog open (zie OPEN_VRAGEN.md).
DELETE { ?p csor:heeftVariabele var:V_860 }
INSERT { ?p csor:heeftVariabele ?nieuw }
WHERE  { VALUES (?p ?nieuw) { (par:P_1317 var:V_2247) (par:P_2025 var:V_2247) (par:P_1318 var:V_2245) (par:P_2646 var:V_2248) }
         ?p csor:heeftVariabele var:V_860 }

# 2026-12-14 Geleidbaarheid herleid naar 25°C (gebruiker): de referentietemperatuur wordt een soort
# waardebepaling (SWB_92, voorstel). Waar 'standaard' (SWB_1) stond, vervangt ze die; bij P_2025
# komt ze naast SWB_12 'na Zahn Wellens' (meerdere soorten waardebepaling per parameter mag).
DELETE { ?p csor:heeftSoortWaardebepaling swb:SWB_1 }
INSERT { ?p csor:heeftSoortWaardebepaling swb:SWB_92 }
WHERE  { VALUES ?p { par:P_1317 par:P_1318 par:P_2646 } ?p csor:heeftSoortWaardebepaling swb:SWB_1 }

# 2026-12-14 idem, labels van de parameteraspecten: '(standaard in' wordt '(herleid naar 25°C in'.
DELETE { ?pa skos:prefLabel ?oud }
INSERT { ?pa skos:prefLabel ?nieuw }
WHERE {
  VALUES ?pa { pas:PAS_2305 pas:PAS_2306 pas:PAS_4366 }
  ?pa skos:prefLabel ?oud .
  FILTER(CONTAINS(STR(?oud), "(standaard in "))
  BIND(STRLANG(REPLACE(STR(?oud), "\\(standaard in ", "(herleid naar 25°C in "), LANG(?oud)) AS ?nieuw)
}

# 2026-12-14 idem, P_2025: SWB_92 naast SWB_12 'na Zahn Wellens'.
INSERT { par:P_2025 csor:heeftSoortWaardebepaling swb:SWB_92 }
WHERE  { par:P_2025 csor:heeftSoortWaardebepaling swb:SWB_12 }

# 2026-12-15 Depositie (keuze b, gebruiker): wet-only depositie (DR_13) = drager atmosferische
# depositie (DR_15, voorstel) + soort waardebepaling nat (SWB_93, voorstel). De wet-only-collector is
# de procedure; het opgevangen deel (alleen nat) is het afkooksel. SWB_1 standaard wordt SWB_93; een
# andere soort waardebepaling (organisch, totaal) blijft, met SWB_93 ernaast.
DELETE { ?p csor:heeftSoortWaardebepaling swb:SWB_1 }
INSERT { ?p csor:heeftSoortWaardebepaling swb:SWB_93 }
WHERE  { ?p csor:heeftDrager dr:DR_13 ; csor:heeftSoortWaardebepaling swb:SWB_1 } ;
INSERT { ?p csor:heeftSoortWaardebepaling swb:SWB_93 }
WHERE  { ?p csor:heeftDrager dr:DR_13 } ;
DELETE { ?p csor:heeftDrager dr:DR_13 }
INSERT { ?p csor:heeftDrager dr:DR_15 }
WHERE  { ?p csor:heeftDrager dr:DR_13 }

# 2026-12-15 idem, bulk depositie (DR_10) = atmosferische depositie (DR_15) + nat + droog (SWB_94).
DELETE { ?p csor:heeftSoortWaardebepaling swb:SWB_1 }
INSERT { ?p csor:heeftSoortWaardebepaling swb:SWB_94 }
WHERE  { ?p csor:heeftDrager dr:DR_10 ; csor:heeftSoortWaardebepaling swb:SWB_1 } ;
INSERT { ?p csor:heeftSoortWaardebepaling swb:SWB_94 }
WHERE  { ?p csor:heeftDrager dr:DR_10 } ;
DELETE { ?p csor:heeftDrager dr:DR_10 }
INSERT { ?p csor:heeftDrager dr:DR_15 }
WHERE  { ?p csor:heeftDrager dr:DR_10 }

# 2026-12-15 idem, labels van de parameteraspecten: '(standaard in wet-only depositie (prec))' wordt
# '(nat in atmosferische depositie)', '(organisch in wet-only depositie (prec))' wordt
# '(organisch, nat in atmosferische depositie)'; bulk analoog met 'nat + droog'.
DELETE { ?pa skos:prefLabel ?oud }
INSERT { ?pa skos:prefLabel ?nieuw }
WHERE {
  ?pa csor:heeftParameter ?p ; skos:prefLabel ?oud .
  ?p csor:heeftDrager dr:DR_15 .
  FILTER(REGEX(STR(?oud), " in (wet-only depositie \\(prec\\)|bulk depositie \\(precip\\))\\)"))
  BIND(REPLACE(STR(?oud), "\\(standaard in wet-only depositie \\(prec\\)\\)", "(nat in atmosferische depositie)") AS ?s1)
  BIND(REPLACE(?s1, " in wet-only depositie \\(prec\\)\\)", ", nat in atmosferische depositie)") AS ?s2)
  BIND(REPLACE(?s2, "\\(standaard in bulk depositie \\(precip\\)\\)", "(nat + droog in atmosferische depositie)") AS ?s3)
  BIND(REPLACE(?s3, " in bulk depositie \\(precip\\)\\)", ", nat + droog in atmosferische depositie)") AS ?s4)
  BIND(STRLANG(?s4, LANG(?oud)) AS ?nieuw)
}

# 2026-12-15 Regen (keuze b, gebruiker): regen is natte atmosferische depositie; de soort neerslag
# (regen, sneeuw, hagel) is een kenmerk van het staal, niet van de drager (zoals oppervlaktewater bij
# water). Eerst samenvoegen: 21 parameters in regen vallen samen met een parameter in wet-only
# depositie (zelfde variabele, na omhangen zelfde drager DR_15 en soort waardebepaling). Hun
# parameteraspecten met een aspect dat de wet-only-parameter al heeft, zijn dubbel: verouderd en
# vervangen door dat parameteraspect.
DELETE { ?oud owl:deprecated false }
INSERT { ?oud owl:deprecated true ; csor:geldigTot "2026-12-15"^^xsd:date ;
         dcterms:valid "2026-12-15"^^xsd:date ; dcterms:isReplacedBy ?nieuw }
WHERE  { VALUES (?oud ?nieuw) { (pas:PAS_4318 pas:PAS_4320) (pas:PAS_4670 pas:PAS_4672) (pas:PAS_4296 pas:PAS_4297)
                (pas:PAS_5265 pas:PAS_4463) (pas:PAS_4432 pas:PAS_4433) (pas:PAS_4594 pas:PAS_4595)
                (pas:PAS_4335 pas:PAS_4337) (pas:PAS_5016 pas:PAS_5020) (pas:PAS_4971 pas:PAS_4972)
                (pas:PAS_4652 pas:PAS_4654) (pas:PAS_4685 pas:PAS_4688) (pas:PAS_4624 pas:PAS_4626)
                (pas:PAS_5136 pas:PAS_5137) (pas:PAS_4139 pas:PAS_4141) (pas:PAS_4480 pas:PAS_4482)
                (pas:PAS_4305 pas:PAS_4306) (pas:PAS_4618 pas:PAS_4623) (pas:PAS_4620 pas:PAS_4622)
                (pas:PAS_5249 pas:PAS_5253) (pas:PAS_4271 pas:PAS_4273) (pas:PAS_4417 pas:PAS_4421)
                (pas:PAS_4726 pas:PAS_4727) }
         ?oud owl:deprecated false }

# 2026-12-15 idem, de overige parameteraspecten van die regenparameters verhuizen naar de
# wet-only-parameter (heeftParameter en heeftParameterAspect, beide richtingen).
DELETE { ?pa csor:heeftParameter ?oud . ?oud csor:heeftParameterAspect ?pa }
INSERT { ?pa csor:heeftParameter ?nieuw . ?nieuw csor:heeftParameterAspect ?pa }
WHERE  { VALUES (?pa ?oud ?nieuw) { (pas:PAS_4319 par:P_2615 par:P_2618) (pas:PAS_4669 par:P_2827 par:P_2828) (pas:PAS_4671 par:P_2827 par:P_2828)
                (pas:PAS_4295 par:P_2602 par:P_2605) (pas:PAS_4431 par:P_2684 par:P_2687) (pas:PAS_4593 par:P_2786 par:P_2789)
                (pas:PAS_4336 par:P_2624 par:P_2627) (pas:PAS_5017 par:P_3048 par:P_3051) (pas:PAS_5018 par:P_3048 par:P_3051)
                (pas:PAS_4970 par:P_3024 par:P_3027) (pas:PAS_4650 par:P_2819 par:P_2822) (pas:PAS_4651 par:P_2819 par:P_2822)
                (pas:PAS_4683 par:P_2830 par:P_2833) (pas:PAS_4684 par:P_2830 par:P_2833) (pas:PAS_4625 par:P_2803 par:P_2804)
                (pas:PAS_5135 par:P_3117 par:P_3120) (pas:PAS_4140 par:P_2506 par:P_2509) (pas:PAS_4481 par:P_2716 par:P_2717)
                (pas:PAS_4619 par:P_2801 par:P_2802) (pas:PAS_5248 par:P_3173 par:P_3174) (pas:PAS_5250 par:P_3173 par:P_3174)
                (pas:PAS_4272 par:P_2588 par:P_2591) (pas:PAS_4418 par:P_2678 par:P_2679) (pas:PAS_4725 par:P_2849 par:P_2852) }
         ?pa csor:heeftParameter ?oud }

# 2026-12-15 idem, de 21 regenparameters zelf: verouderd en vervangen door de wet-only-parameter.
DELETE { ?oud owl:deprecated false }
INSERT { ?oud owl:deprecated true ; csor:geldigTot "2026-12-15"^^xsd:date ;
         dcterms:valid "2026-12-15"^^xsd:date ; dcterms:isReplacedBy ?nieuw }
WHERE  { VALUES (?oud ?nieuw) { (par:P_2615 par:P_2618) (par:P_2827 par:P_2828) (par:P_2602 par:P_2605)
                (par:P_3179 par:P_2706) (par:P_2684 par:P_2687) (par:P_2786 par:P_2789)
                (par:P_2624 par:P_2627) (par:P_3048 par:P_3051) (par:P_3024 par:P_3027)
                (par:P_2819 par:P_2822) (par:P_2830 par:P_2833) (par:P_2803 par:P_2804)
                (par:P_3117 par:P_3120) (par:P_2506 par:P_2509) (par:P_2716 par:P_2717)
                (par:P_2609 par:P_2610) (par:P_2801 par:P_2802) (par:P_3173 par:P_3174)
                (par:P_2588 par:P_2591) (par:P_2678 par:P_2679) (par:P_2849 par:P_2852) }
         ?oud owl:deprecated false }

# 2026-12-15 idem, alle parameters met DR_11 regen (ook de verouderde) krijgen DR_15 atmosferische
# depositie en SWB_93 nat: SWB_1 standaard wordt SWB_93, een andere soort waardebepaling blijft ernaast.
DELETE { ?p csor:heeftSoortWaardebepaling swb:SWB_1 }
INSERT { ?p csor:heeftSoortWaardebepaling swb:SWB_93 }
WHERE  { ?p csor:heeftDrager dr:DR_11 ; csor:heeftSoortWaardebepaling swb:SWB_1 } ;
INSERT { ?p csor:heeftSoortWaardebepaling swb:SWB_93 }
WHERE  { ?p csor:heeftDrager dr:DR_11 } ;
DELETE { ?p csor:heeftDrager dr:DR_11 }
INSERT { ?p csor:heeftDrager dr:DR_15 }
WHERE  { ?p csor:heeftDrager dr:DR_11 }

# 2026-12-15 idem, labels van de parameteraspecten: '(standaard in regen)' wordt '(nat in
# atmosferische depositie)', '(organisch in regen)' wordt '(organisch, nat in atmosferische depositie)'.
DELETE { ?pa skos:prefLabel ?oud }
INSERT { ?pa skos:prefLabel ?nieuw }
WHERE {
  ?pa csor:heeftParameter ?p ; skos:prefLabel ?oud .
  ?p csor:heeftDrager dr:DR_15 .
  FILTER(REGEX(STR(?oud), " in regen\\)"))
  BIND(REPLACE(STR(?oud), "\\(standaard in regen\\)", "(nat in atmosferische depositie)") AS ?s1)
  BIND(REPLACE(?s1, " in regen\\)", ", nat in atmosferische depositie)") AS ?s2)
  BIND(STRLANG(?s2, LANG(?oud)) AS ?nieuw)
}
