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
