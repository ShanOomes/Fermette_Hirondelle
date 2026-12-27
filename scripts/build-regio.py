#!/usr/bin/env python3
"""
Genereert de regiopagina's van vakantiehuishirondelle.nl:

  regio/index.html                       (overzicht / hub)
  regio/baie-de-somme-en-kust/index.html
  regio/fietsen-en-wandelen/index.html
  regio/steden-en-cultuur/index.html
  regio/eten-en-praktisch/index.html

Gebruik:
  python3 scripts/build-regio.py                 # productie: schrijft naar ./regio/
  python3 scripts/build-regio.py --preview DIR   # preview: schrijft een volledige
                                                 # kopie met expliciete index.html-links naar DIR

Tekst aanpassen? Pas de PAGES-lijst hieronder aan en draai het script opnieuw,
daarna `npm run build:css`.
"""
import json
import os
import re
import shutil
import sys
from datetime import date
from html import escape

from blog_posts import load_posts, nl_date

SITE = "https://vakantiehuishirondelle.nl"
TODAY = date.today().isoformat()
ASSET_VERSION = "20270107"  # verhoog na elke wijziging in css/tailwind.css of js/getij.js

# Gepubliceerde blogberichten. Zolang dit leeg is, staat er nergens een link naar de blog.
BLOG_POSTS = load_posts()

# --------------------------------------------------------------------------
# Inhoud
# --------------------------------------------------------------------------

HUB = {
    "slug": "",
    "title": "Baai van de Somme: wat te doen? Regiogids | Hirondelle",
    "h1": "Wat te doen in de Baai van de Somme en omgeving",
    "overline": "Regiogids",
    "description": "Tips voor de Baai van de Somme (Baie de Somme): zeehonden, krijtrotsen, fietsen, golf, Abbeville, Amiens en lokale specialiteiten.",
    "image": "@hub",
    "image_alt": "",
}

ARTICLES = [
    {
        "slug": "baie-de-somme-en-kust",
        "card_title": "Baie de Somme & de kust",
        "card_text": "Zeehonden bij Le Hourdel, het stoomtreintje, Saint-Valery, Le Crotoy en de krijtrotsen van Ault tot Mers-les-Bains.",
        "title": "Zeehonden in de Baai van de Somme en de kust | Hirondelle",
        "h1": "De Baai van de Somme en de kust",
        "overline": "Regiogids · Kust",
        "description": "Baai van de Somme: zeehonden bij Le Hourdel, de baai oversteken met een gids, het stoomtreintje, Saint-Valery en de krijtrotsen van Ault.",
        "image": "@baie",
        "image_alt": "",
        "body": """
<p class="lead">Vanuit Bouillancourt ben je in zo'n twintig minuten aan de Baai van de Somme (in het Frans <em>Baie de Somme</em>): een uitgestrekte riviermonding waar het landschap twee keer per dag verandert met eb en vloed. Hieronder onze favoriete plekken aan de kust, van noord naar zuid.</p>

<h2>Waarom de Baie de Somme zo bijzonder is</h2>
<p>De baai heeft het label <strong>Grand Site de France</strong> en hoort bij de club van "mooiste baaien ter wereld". Ze is ook een beschermd wetland van internationaal belang (Ramsar). Bij eb valt een enorme vlakte van zand, slik en kwelders droog. Bij vloed loopt alles weer vol en drijven de vogels het land in. Er leeft de grootste kolonie gewone zeehonden van Frankrijk. Op de kwelders grazen schapen, en de goudkleurige Henson-paarden zijn hier speciaal voor ritten door de baai gefokt. Alles draait hier om het getij. Daarom hebben we daar een aparte pagina over gemaakt, met een interactieve illustratie: <a href="../eb-en-vloed/">Eb en vloed in de baai</a>.</p>

<h2>Zeehonden spotten bij Le Hourdel</h2>
<p>Op de zandbanken van de baai leeft een flinke kolonie gewone en grijze zeehonden. De makkelijkste plek om ze te zien is de punt van <strong>Le Hourdel</strong>, bij de vuurtoren in de gemeente Cayeux-sur-Mer (ca. 25 km). Parkeer bij het haventje, vlak bij de vuurtoren, en loop het pad naar de baai op. Parkeren is in het gehucht het hele jaar betaald. Bij eb liggen de zeehonden op de zandbanken; in juni, juli en augustus staan er dagelijks rond laagwater gidsen van Picardie Nature die je uitleg geven.</p>
<ul>
  <li>Neem een verrekijker mee en blijf op zo'n 300 meter afstand. Tilt een zeehond zijn kop op, dan ben je te dichtbij.</li>
  <li>Wil je dichterbij en meer leren? Er zijn begeleide natuurwandelingen vanaf Le Hourdel en Le Crotoy (reserveren via het toeristenbureau).</li>
  <li>Houd honden aangelijnd en volg de bordjes: in delen van het natuurreservaat zijn honden niet toegestaan.</li>
  <li>Wanneer liggen ze op de banken? Dat hangt van het tij af: zie <a href="../eb-en-vloed/">Eb en vloed in de baai</a>.</li>
</ul>

{{fig:seals|Zeehonden rusten bij laagwater op de zandbanken.}}

<h2>De baai te voet oversteken — alleen met een gids</h2>
<p>Bij laagwater kun je de baai tussen Le Crotoy en Saint-Valery-sur-Somme te voet oversteken: een tocht van zo'n 7 km door slik, zandbanken en kwelders, met soms een geul waar je doorheen waadt. Dat is een geweldige ervaring, maar <strong>doe het nooit op eigen houtje</strong>. Het water komt snel op en geulen verplaatsen zich; de oversteek is alleen veilig met een erkende gids die de getijden kent. Reken op ongeveer drie uur en neem schoenen mee die nat mogen worden.</p>

<h2>Het stoomtreintje: Chemin de Fer de la Baie de Somme</h2>
<p>Sinds 1887 rijdt er een smalspoortreintje rond de baai, tegenwoordig onderhouden door vrijwilligers. Het verbindt <strong>Le Crotoy, Noyelles-sur-Mer, Saint-Valery-sur-Somme en Cayeux-sur-Mer</strong> en tuft op zijn gemak langs kwelders en grazende schapen. Leuk idee: neem 's ochtends de trein van Le Crotoy naar Saint-Valery (ongeveer een uur), lunch daar en ga terug met de trein of op de fiets. Tussen Le Crotoy, Noyelles en Saint-Valery rijdt de trein grofweg van februari tot in november, maar niet elke dag. Het stuk naar Cayeux is alleen van april tot half september open. Kijk voor de dienstregeling op <a href="https://www.chemindefer-baiedesomme.fr/" target="_blank" rel="noopener">chemindefer-baiedesomme.fr</a>.</p>

{{fig:train|Het stoomtreintje rijdt rond de baai van Le Crotoy naar Cayeux.}}

<h2>Saint-Valery-sur-Somme</h2>
<p>Op ca. 19 km van het huis. Een stadje met twee gezichten: beneden het haventje en de vissersbuurt, boven de middeleeuwse ommuurde stad met de Guillaumepoort. De boulevard langs de baai is perfect voor een avondwandeling bij zonsondergang. Er zijn genoeg terrassen en restaurants, en in de zomer is het druk — kom vroeg of buiten de weekenden.</p>

<h2>Le Crotoy</h2>
<p>Op ca. 23 km. Een gezellige badplaats met een haventje, vishandels en een strand dat op het zuiden ligt, wat aan deze kust uitzonderlijk is. Vanaf Le Crotoy vertrekken ook wandelingen de baai in en het stoomtreintje.</p>

<h2>Parc du Marquenterre</h2>
<p>Aan de noordkant van de baai (ca. 38 km) ligt dit vogelpark van zo'n 200 hectare duinen, moerassen en dennenbos, midden in het nationale natuurreservaat. Via wandelpaden kom je bij vogelkijkhutten met uitzicht op lepelaars, reigers en duizenden trekvogels. Verrekijkers kun je ter plekke huren. Openingstijden wisselen per seizoen: check <a href="https://www.parcdumarquenterre.fr/" target="_blank" rel="noopener">parcdumarquenterre.fr</a>.</p>

{{fig:marq|Lepelaars zie je in het voorjaar en de zomer volop rond de baai.}}

<h2>Te paard door de baai</h2>
<p>Het <strong>Henson-paard</strong> is een stevig, goudkleurig rijpaard dat in de jaren '70 in de Marquenterre is gefokt, juist voor tochten door de baai. Bij verschillende maneges rond Saint-Quentin-en-Tourmont, Rue en Fort-Mahon kun je een buitenrit maken, ook als beginner. In de tweede helft van oktober is er de <strong>Trans'Henson</strong>: honderden paarden trekken dan samen door de baai, en je kunt als toeschouwer meelopen.</p>

{{fig:henson|Henson-paarden tijdens de jaarlijkse Trans'Henson.}}

<h2>Cap Hornu</h2>
<p>Net buiten Saint-Valery, richting Le Hourdel, ligt Cap Hornu: een groene landtong met een van de mooiste uitzichten over de baai. Je kunt er vanuit Saint-Valery naartoe lopen of fietsen, langs de dijk.</p>

<h2>Krijtrotsen: Ault, Bois de Cise en Mers-les-Bains</h2>
<p>Ten zuiden van de baai begint de kust met witte krijtrotsen, de start van de Côte d'Albâtre. <strong>Ault</strong> (ca. 25 km) ligt bovenop de rotsen en heeft een prachtig uitzicht op zee. Net ten zuiden ligt het <strong>Bois de Cise</strong>, een bos met oude villa's en paden die naar een strandje tussen de kliffen lopen. Nog iets verder ligt <strong>Mers-les-Bains</strong> (ca. 30 km), met een boulevard vol kleurrijke Belle Époque-villa's. Steek daarna de brug over naar Le Tréport, neem de gratis kabelspoorbaan naar de top van de klif en geniet van het uitzicht.</p>
{{fig:ault|De krijtrotsen bij Ault, het begin van de Côte d'Albâtre.}}
{{fig:mers|De Belle Époque-villa's van Mers-les-Bains.}}
<p class="note"><i class="fa-solid fa-triangle-exclamation"></i> Blijf op de kliffen ruim weg van de rand en loop beneden niet vlak langs de voet van de rotsen: er komen regelmatig stukken krijt naar beneden. Let bij strandwandelingen op het opkomend tij.</p>

<h2>Handig om te weten</h2>
<ul>
  <li><strong>Getijden</strong> bepalen bijna alles aan deze kust. De tijden van vandaag en morgen vind je op onze pagina <a href="../eb-en-vloed/">Eb en vloed in de baai</a>.</li>
  <li>Het toeristenbureau van de Baie de Somme heeft kantoren in onder meer Saint-Valery, Cayeux en Abbeville: <a href="https://www.tourisme-baiedesomme.fr/" target="_blank" rel="noopener">tourisme-baiedesomme.fr</a>.</li>
  <li>Neem altijd een windjack mee, ook in de zomer: aan de baai kan het flink waaien.</li>
</ul>
""",
    },
    {
        "slug": "fietsen-en-wandelen",
        "card_title": "Fietsen & wandelen",
        "card_text": "De Vélomaritime langs de kust, de vlakke route langs de Somme en knooppunten. Plus golf, strandzeilen en spoorfietsen.",
        "title": "Fietsen en wandelen: Baai van de Somme | Hirondelle",
        "h1": "Fietsen en wandelen rond de Baai van de Somme",
        "overline": "Regiogids · Actief",
        "description": "Fietsen rond de Baai van de Somme via de Vélomaritime en het Sommekanaal, met knooppunten, wandelingen langs de kliffen en golf.",
        "image": "@fiets",
        "image_alt": "",
        "body": """
<p class="lead">Rond het huis is het rustig en groen, met glooiende heuvels en kleine weggetjes tussen de dorpen. Lekker om te fietsen en te wandelen, al is het hier en daar flink klimmen. Wil je het vlak? Ga dan naar de kust of de Sommevallei.</p>

<h2>Vanuit het huis</h2>
<p>Bouillancourt ligt in een dal. Vanaf de voordeur loop of fiets je zo de velden in, via landweggetjes naar buurdorpen als Béhen, Moyenneville en Miannay. Gasten noemen de omgeving "glooiend, dus uitdagend": reken op een paar stevige hellingen. Een e-bike is hier geen overbodige luxe.</p>

<h2>De Vélomaritime (EuroVelo 4) rond de baai</h2>
<p>De Europese fietsroute langs de Kanaalkust loopt dwars door de Baie de Somme. Het mooiste stuk is de vrijliggende fietsroute rond de baai, <strong>van Le Hourdel via Saint-Valery-sur-Somme en Noyelles-sur-Mer naar Le Crotoy</strong>: vlak, goed geasfalteerd en met steeds weer uitzicht op het water. Van Cayeux tot Le Crotoy is het zo'n 29 km. In Saint-Valery moet je even afstappen bij het spoor van het stoomtreintje.</p>
<ul>
  <li>Tip: neem je fiets gratis mee in het <a href="https://www.chemindefer-baiedesomme.fr/" target="_blank" rel="noopener">stoomtreintje</a> (zolang er plek is) en fiets één kant terug.</li>
  <li>Richting het zuiden gaat de route via Ault en Mers-les-Bains naar Le Tréport. Let op: dat stuk is heuvelachtiger, met een steile afdaling naar Mers.</li>
  <li>Route en etappes: <a href="https://www.lavelomaritime.fr/" target="_blank" rel="noopener">lavelomaritime.fr</a>.</li>
</ul>

<h2>Langs de Somme: Abbeville – Saint-Valery</h2>
<p>De <strong>Véloroute Vallée de Somme</strong> volgt het jaagpad langs het kanaal van Abbeville naar Saint-Valery-sur-Somme: ongeveer 16 km, helemaal vlak en geschikt voor gezinnen. Onderweg kun je stoppen bij het vogelreservaat van Grand-Laviers (entree € 8, op maandag en een groot deel van januari dicht). Abbeville ligt op ca. 11 km van het huis, dus dit is een mooie halve dag: fiets naar de kust, eet iets in Saint-Valery en fiets terug.</p>

<h2>Knooppunten: "Somme à vélo"</h2>
<p>Net als in Nederland en België heeft de Somme een netwerk van fietsknooppunten op rustige weggetjes. Je kiest een startpunt, noteert een reeks nummers en volgt de bordjes. Rond de baai zijn er ook nog verschillende bewegwijzerde rondjes. Een gratis kaart krijg je bij het toeristenbureau, of <a href="https://www.tourisme-baiedesomme.fr/itineraire/le-reseau-points-noeuds-la-somme-a-velo/" target="_blank" rel="noopener">download hem als pdf</a>.</p>

<h2>Fiets huren</h2>
<p>In Abbeville, Noyelles-sur-Mer, Saint-Valery-sur-Somme en Le Crotoy zijn verhuurders, vaak ook met e-bikes en kinderzitjes. In het hoogseizoen is reserveren verstandig. Het <a href="https://www.tourisme-baiedesomme.fr/" target="_blank" rel="noopener">toeristenbureau</a> heeft een actueel overzicht.</p>

<h2>Wandelen</h2>
<ul>
  <li><strong>Pointe du Hourdel</strong>: een rondje over het kiezelstrand en langs de baai, met kans op zeehonden. Vlak en makkelijk.</li>
  <li><strong>Ault en Bois de Cise</strong>: een wandeling over de kliffen en door het bos met villa's. Prachtige uitzichten, maar ook een paar steile, soms modderige stukken. Blijf weg van de klifrand.</li>
  <li><strong>Parc du Marquenterre</strong>: wandelpaden van een paar kilometer langs vogelkijkhutten.</li>
  <li><strong>De baai oversteken</strong>: alleen met een erkende gids (zie <a href="../baie-de-somme-en-kust/">Baie de Somme & kust</a>).</li>
</ul>
<p>Een tip van een van onze gasten: fiets bij Saint-Valery-sur-Somme langs de kust en de krijtrotsen.</p>

<h2>Golf</h2>
<ul>
  <li><strong>Le Touquet</strong> (ca. 66 km, zo'n 50 minuten rijden): een prachtige plek om te golfen en de rit waard. Er zijn drie banen: La Mer (18 holes) tussen de duinen, La Forêt (18 holes) in het bos en Le Manoir (9 holes). Starttijden en prijzen: <a href="https://www.letouquetgolfresort.com/en/" target="_blank" rel="noopener">letouquetgolfresort.com</a>.</li>
  <li><strong>Belle Dune</strong> in Fort-Mahon-Plage (ca. 48 km): 18 holes in de duinen, ten noorden van de baai. Meer informatie bij <a href="https://www.somme-tourisme.com/activite/golf-de-belle-dune/" target="_blank" rel="noopener">Somme Tourisme</a>.</li>
  <li><strong>Nampont Saint-Martin</strong> (ca. 39 km): de dichtstbijzijnde van de drie, met twee banen van 18 holes in het groen en het hele jaar open. Zie <a href="https://www.nampontgolfclub.com" target="_blank" rel="noopener">nampontgolfclub.com</a>.</li>
</ul>

<h2>Ook leuk om te doen</h2>
<ul>
  <li><strong>Strandzeilen</strong> (<em>char à voile</em>): bij laagwater over het brede strand van Fort-Mahon-Plage of Quend-Plage (ca. 48 km). Er zijn lessen voor beginners, bij <a href="https://eolia.info/char-a-voile-en-baie-de-somme/" target="_blank" rel="noopener">Eolia</a> ook voor kinderen vanaf 7 jaar. De tijden hangen van het tij en de wind af, dus reserveer.</li>
  <li><strong>Spoorfietsen</strong> (<em>vélorail</em>): trap vanuit het station van Cayeux-sur-Mer (ca. 28 km) over het spoor, 5,6 of 10 km heen en terug. Leuk met kinderen vanaf 1 jaar. Data en reserveren: <a href="https://www.velorail-baiedesomme.fr/nos-parcours-and-tarifs" target="_blank" rel="noopener">velorail-baiedesomme.fr</a>.</li>
  <li><strong>Paardrijden</strong>: aan de noordkant van de baai zijn maneges die buitenritten maken op Henson-paarden, ook voor beginners. Meer daarover lees je bij <a href="../baie-de-somme-en-kust/">Baie de Somme & kust</a>.</li>
</ul>
""",
    },
    {
        "slug": "steden-en-cultuur",
        "card_title": "Steden & cultuur",
        "card_text": "Abbeville op 11 km, Amiens met zijn kathedraal en drijvende tuinen, en de middeleeuwse stad van Saint-Valery.",
        "title": "Amiens, Abbeville en meer: dagtrips in de Somme | Hirondelle",
        "h1": "Steden en cultuur rond de Baai van de Somme",
        "overline": "Regiogids · Steden",
        "description": "Dagtrips vanuit Bouillancourt: de kathedraal en hortillonnages van Amiens, Abbeville, Saint-Valery en de villa's van Mers-les-Bains.",
        "image": "@amiens",
        "image_alt": "",
        "body": """
<p class="lead">Na een paar dagen strand en natuur heb je misschien zin in een stad. Abbeville ligt om de hoek, Amiens is een mooie dagtrip en langs de kust liggen historische stadjes.</p>

<h2>Abbeville (ca. 11 km)</h2>
<p>De dichtstbijzijnde stad, voor boodschappen, de markt en een terrasje. Het grote pronkstuk is de <strong>Collégiale Saint-Vulfran</strong>, een kerk in flamboyante gotiek met een indrukwekkende westgevel, gebouwd tussen de late 15e en de 17e eeuw. De toegang is gratis, maar op zondag en maandag en in een deel van de winter is de kerk dicht. Abbeville werd in beide wereldoorlogen zwaar getroffen, en dat zie je aan de stad: tussen het historische erfgoed staat veel naoorlogse bouw.</p>
<ul>
  <li>Het <strong>belfort</strong> uit 1209 staat op de UNESCO-werelderfgoedlijst. Het museum Boucher-de-Perthes dat erin zit, is <em>gesloten voor verbouwing tot naar verwachting eind 2028</em>.</li>
  <li>Op donderdag en zaterdag is er markt op en rond de Place Jacques Becq.</li>
  <li>Vanaf station Abbeville gaan rechtstreekse treinen naar Parijs en Amiens.</li>
</ul>

{{fig:vulfran|De gotische gevel van de Collégiale Saint-Vulfran in Abbeville.}}

<h2>Amiens (ca. 60 km, zo'n 50 minuten rijden)</h2>
<p>De hoofdstad van de Somme is een volle dag waard.</p>
<ul>
  <li><strong>Kathedraal Notre-Dame</strong>: de grootste kathedraal van Frankrijk, gebouwd vanaf 1220 en sinds 1981 UNESCO-werelderfgoed. De torens beklim je met een gids, op vaste tijden en niet op dinsdag; reserveer vooraf. 's Avonds wordt de gevel gratis belicht in de kleuren die hij in de middeleeuwen had: in de zomer (in 2026 van half juli tot half september) en rond kerst (eind november tot eind december).</li>
  <li><strong>Les Hortillonnages</strong>: honderden moestuinen op eilandjes, verbonden door tientallen kilometers kanaal, vlak bij de binnenstad. Je bezoekt ze met een rondvaart in een traditionele platte boot, ongeveer van april tot en met oktober.</li>
  <li><strong>Quartier Saint-Leu</strong>: een oud wijkje met kanaaltjes, kleurige huizen en veel terrassen. Hier eindig je de dag.</li>
  <li>Op zaterdag is er op de Place Parmentier de <em>marché sur l'eau</em> met groente van de hortillons.</li>
</ul>
<p>Meer informatie: <a href="https://www.amiens-tourisme.com/" target="_blank" rel="noopener">amiens-tourisme.com</a>.</p>

{{fig:hort|De hortillonnages: moestuinen op eilandjes, midden in Amiens.}}

<h2>Saint-Valery-sur-Somme</h2>
<p>De middeleeuwse bovenstad met de stadsmuren en de Guillaumepoort is een mooie wandeling. Meer over Saint-Valery lees je bij <a href="../baie-de-somme-en-kust/">Baie de Somme & kust</a>.</p>

<h2>Le Tréport, Mers-les-Bains en Eu (ca. 30 km)</h2>
<p>Op de grens van Picardië en Normandië liggen drie "zustersteden" naast elkaar. In <strong>Le Tréport</strong> vind je een vissershaven met vismarkt en een gratis kabelspoorbaan naar de top van de kliffen. <strong>Mers-les-Bains</strong> heeft een boulevard met honderden Belle Époque-villa's, en <strong>Eu</strong> is een historisch stadje met een kasteel en een grote kerk. Het kasteelmuseum is open van half maart tot begin november, behalve op dinsdag en vrijdagochtend. Prima te combineren op één dag.</p>

<h2>Kastelen, abdijen en tuinen</h2>
<ul>
  <li><strong>Kasteel van Rambures</strong> (ca. 22 km): een 15e-eeuwse burcht met ingerichte kamers, een park en een rozentuin. Open van maart tot en met oktober, maar in het voor- en najaar niet elke dag. <a href="https://www.tourisme-aumale-blangy.fr/office-de-tourisme-daumale-blangy/decouvrir-notre-territoire/culture/le-chateau-fort-de-rambures/" target="_blank" rel="noopener">Bekijk de openingsdagen</a> voordat je gaat.</li>
  <li><strong>Abdij van Saint-Riquier</strong> (ca. 22 km): een grote gotische abdijkerk in een klein stadje. Op zondag is het abdijcomplex dicht. <a href="https://www.tourisme-en-hautsdefrance.com/offres/abbaye-de-saint-riquier-saint-riquier-fr-3274722/" target="_blank" rel="noopener">Openingstijden</a>.</li>
  <li><strong>Abdij en tuinen van Valloires</strong> (ca. 42 km): een 18e-eeuwse abdij met een rondleiding, en grote tuinen om doorheen te dwalen. Open van eind maart tot begin november: <a href="https://www.jardinsdevalloires.fr/" target="_blank" rel="noopener">jardinsdevalloires.fr</a>.</li>
</ul>

<h2>Herinneringen aan de Eerste Wereldoorlog</h2>
<p>Ten oosten van Amiens liggen de slagvelden van de Somme, met tal van herdenkingsplaatsen en militaire begraafplaatsen. Dichter bij huis ligt in Nolette (Noyelles-sur-Mer) een begraafplaats voor Chinese arbeiders die tijdens de oorlog voor de geallieerden werkten. Een stille, bijzondere plek.</p>
""",
    },
    {
        "slug": "eten-en-praktisch",
        "card_title": "Eten & praktisch",
        "card_text": "Lam van de kwelders, zeekraal, ficelle picarde, markten en brocantes, en boodschappen dicht bij het huis.",
        "title": "Eten, markten en praktische tips in de Somme | Hirondelle",
        "h1": "Eten, markten en praktische tips",
        "overline": "Regiogids · Praktisch",
        "description": "Proef agneau de prés-salés en zeekraal, vind markten en brocantes, en lees waar je boodschappen doet rond de Baai van de Somme.",
        "image": "@sal",
        "image_alt": "",
        "body": """
<p class="lead">Picardië is geen culinaire bestemming die in elke reisgids staat, en dat is precies de charme. Hieronder wat je zeker moet proeven, waar je boodschappen doet en wat handig is om te weten.</p>

<h2>Proeven</h2>
<ul>
  <li><strong>Agneau de prés-salés de la Baie de Somme</strong>: lam dat graast op de kwelders die bij hoogwater onderlopen. Het vlees heeft een eigen, licht zilte smaak en is beschermd met een Europees AOP-keurmerk. Je vindt het bij slagers en op menukaarten rond de baai.</li>
  <li><strong>Ficelle picarde</strong>: een flensje gevuld met ham en champignons, gegratineerd in de oven met room en kaas.</li>
  <li><strong>Flamiche aux poireaux</strong>: een hartige preitaart.</li>
  <li><strong>Gâteau battu</strong>: een hoge, luchtige brioche, typisch Picardisch.</li>
  <li><strong>Zeekraal (salicorne)</strong>, mosselen en vers gevangen vis bij de vishandels in de havens van Le Crotoy en Le Tréport.</li>
</ul>

<h2>Zelf zeekraal plukken?</h2>
<p>Het grootste deel van de Franse zeekraal komt uit de Baie de Somme. In de zomer staat het knapperige, zilte plantje volop op de kwelders. Lekker rauw door een salade, of kort geblancheerd bij vis. Wil je zelf plukken, let dan op:</p>
<ul>
  <li>Plukken mag alleen in het <strong>seizoen dat de prefectuur ieder jaar vastlegt</strong> (in 2026 van 1 juni tot en met 31 augustus), en alleen voor eigen gebruik: maximaal 500 gram per persoon per dag.</li>
  <li>In het natuurreservaat is al het andere plukken verboden. Andere kwelderplanten laat je dus staan.</li>
  <li>Knip de toppen af en trek de plant niet uit de grond.</li>
  <li>Let op het tij. De kwelders lopen bij vloed onder.</li>
</ul>
<p>Twijfel je? Vraag het na bij het toeristenbureau, of koop een bakje bij de vishandel of op de markt.</p>

<h2>Rommelmarkten: brocantes en vide-greniers</h2>
<p>Van het voorjaar tot het najaar is er bijna elk weekend wel ergens in de buurt een <em>brocante</em> of <em>vide-grenier</em> (rommelmarkt), vaak met een eet- en drinkkraam erbij. Een mooie manier om in de dorpen te komen en een souvenir te vinden. Op <a href="https://brocabrac.fr/80/" target="_blank" rel="noopener">brocabrac.fr</a> staat een actuele agenda voor de Somme, te filteren op datum. In april en begin oktober is er in Amiens bovendien een grote <em>réderie</em>.</p>

<div class="br-box" data-brocantes hidden>
  <table>
    <caption>Komende brocantes in de buurt</caption>
    <thead><tr><th scope="col">Datum</th><th scope="col">Plaats</th><th scope="col">Wat</th></tr></thead>
    <tbody></tbody>
  </table>
  <p class="br-note">Bron: <a href="https://brocabrac.fr/80/" target="_blank" rel="noopener">Brocabrac</a>, bijgewerkt op <span data-br-checked></span>. Afstanden zijn hemelsbreed vanaf Bouillancourt. Een markt kan verzet of afgelast worden en er komen steeds nieuwe bij: kijk voor vertrek even op de link of op de volledige agenda.</p>
</div>
<script src="../../js/brocantes.js?v=20261226" data-root="../../" defer></script>

<h2>Markten</h2>
<ul>
  <li><strong>Abbeville</strong>: donderdag en zaterdag, op en rond de Place Jacques Becq. Op donderdag duurt hij tot ongeveer 17:00, op zaterdag tot 14:00.</li>
  <li><strong>Amiens</strong>: zaterdag de <em>marché sur l'eau</em> in Saint-Leu, met groente uit de hortillonnages.</li>
  <li><strong>Saint-Valery-sur-Somme</strong>: woensdag- en zondagochtend. In juli en augustus is er op vrijdagavond ook een avondmarkt langs de baai.</li>
  <li><strong>Le Crotoy</strong>: dinsdag- en vrijdagochtend.</li>
  <li>In de zomer zijn er in veel dorpen <em>marchés nocturnes</em>: avondmarkten met eten en muziek.</li>
</ul>
<p>Marktdagen kunnen per seizoen verschillen. Vraag het na bij het <a href="https://www.tourisme-baiedesomme.fr/" target="_blank" rel="noopener">toeristenbureau</a> of zoek op "marché" plus de plaatsnaam.</p>

<h2>Boodschappen</h2>
<ul>
  <li><strong>Supermarkten</strong>: in en rond Abbeville (ca. 11 km) vind je meerdere grote supermarkten en hypermarkten, ook op zondagochtend open.</li>
  <li><strong>Bakker</strong>: in Abbeville en in een paar dorpen in de buurt, zoals Quesnoy-le-Montant. Een vers stokbrood bij het ontbijt hoort erbij.</li>
  <li><strong>Tanken en pinnen</strong>: in Abbeville.</li>
</ul>

<h2>Uit eten</h2>
<p>De meeste restaurants vind je in Saint-Valery-sur-Somme, Le Crotoy en Abbeville. Houd rekening met Franse tijden: lunch van ongeveer 12:00 tot 14:00, diner vanaf ongeveer 19:00. Daartussen is de keuken vaak dicht. In het hoogseizoen en in het weekend is reserveren aan te raden. Het toeristenbureau van de Baie de Somme heeft een restaurantgids.</p>

<h2>Praktisch</h2>
<ul>
  <li><strong>Apotheek en dokter</strong>: in Abbeville zitten meerdere apotheken, en in het dorp Huppy zit er ook een. Het ziekenhuis van Abbeville heeft een spoedeisende hulp die dag en nacht open is.</li>
  <li><strong>Noodnummer</strong>: 112 (Europees) of 15 (Franse ambulance).</li>
  <li><strong>Trein</strong>: station Abbeville heeft verbindingen met Parijs, Amiens en de kust.</li>
  <li><strong>Afstand vanuit Nederland</strong>: Utrecht – Bouillancourt is zo'n 450 km, ongeveer 5 uur rijden via België en Noord-Frankrijk.</li>
</ul>
""",
    },
]

TIDE_BODY = r"""
<p class="lead">In de Baai van de Somme (<em>Baie de Somme</em>) bepaalt het getij wat je kunt doen. Twee keer per dag loopt de baai bijna helemaal leeg en weer vol. Een volledige cyclus duurt ruim 12 uur. Hieronder zie je hoe het getij er nu voor staat.</p>


<h2>Het getij nu</h2>
<div id="getij-nu" class="getij-nu not-prose" hidden>
  <div class="gn-head">
    <p class="gn-phase"></p>
    <p class="gn-next"></p>
  </div>
  <svg class="gn-scene" viewBox="0 0 360 214" role="img"></svg>
  <div class="gn-days" role="group" aria-label="Kies een dag"></div>
  <div class="gn-body">
    <p class="gn-uitleg" aria-live="polite"></p>
    <div class="gn-som" hidden></div>
    <p class="gn-hoe" hidden></p>
    <svg class="gn-curve" viewBox="0 0 360 118" aria-hidden="true"></svg>
    <p class="gn-tijden sr-only"></p>
    <p class="gn-src"><span class="gn-weer-bron" hidden>Weer: <a href="https://www.data.gouv.fr/datasets/donnees-de-modele-de-surcote-oceanique-hycom2d-warp-resolution-0-04deg" target="_blank" rel="noopener">Météo-France</a>, bijgewerkt <span class="gn-weer-tijd"></span>. De verdeling tussen wind en luchtdruk is een schatting. Waarschuwingen: <a href="https://vigilance.meteofrance.fr/" target="_blank" rel="noopener">Vigilance</a>.</span> Getij: zelf berekend met metingen van de Shom in Dieppe en Boulogne-sur-Mer (<a href="https://dx.doi.org/10.17183/REFMAR#RONIM" target="_blank" rel="noopener">REFMAR</a>, Licence Ouverte 2.0), ongeveer ±15 minuten en niet geschikt voor de scheepvaart. Officiële tijden: <a href="https://maree.shom.fr/" target="_blank" rel="noopener">maree.shom.fr</a>.</p>
  </div>
</div>
<script src="../../js/getij-nu.js?v=20270107" defer></script>
<noscript><p>Zet JavaScript aan om het getij van dit moment te zien, of bekijk de officiële tijden op <a href="https://maree.shom.fr/">maree.shom.fr</a>.</p></noscript>

<h2>Speel met het getij</h2>
<p>Hieronder zie je wat het tij met de baai doet. De schuif staat op dit moment; sleep hem of druk op afspelen.</p>
<div class="tide-widget not-prose" id="tide">
  <svg viewBox="0 0 800 440" role="img" aria-labelledby="tide-title tide-desc" class="tide-map">
    <title id="tide-title">Schematische kaart van de Baie de Somme bij wisselend tij</title>
    <desc id="tide-desc">Een vereenvoudigde kaart met de zee links, Le Crotoy en het Parc du Marquenterre aan de noordkant, Saint-Valery-sur-Somme en Le Hourdel aan de zuidkant. Met de schuifregelaar zie je de baai leeglopen en vollopen.</desc>
    <defs>
      <linearGradient id="t-sea" x1="0" x2="1"><stop offset="0" stop-color="#5E8A9B"/><stop offset="1" stop-color="#7FA7B5"/></linearGradient>
      <pattern id="t-marsh" width="8" height="8" patternUnits="userSpaceOnUse"><rect width="8" height="8" fill="#B9C2A3"/><path d="M1 7 L2 4 M5 7 L6 3" stroke="#8E9C78" stroke-width="1"/></pattern>
    </defs>
    <!-- sea -->
    <rect x="0" y="0" width="800" height="440" fill="url(#t-sea)"/>
    <!-- bay bottom (sand / mud) -->
    <path d="M120 150 C220 120 330 120 430 140 C520 155 600 175 700 200 L800 205 L800 250 L700 262 C600 290 520 320 430 330 C320 345 220 330 120 300 Z" fill="#E6D6B8"/>
    <!-- salt marsh (kwelders) along edges -->
    <path d="M430 140 C520 155 600 175 700 200 L800 205 L800 214 L700 212 C610 192 530 178 440 166 Z" fill="url(#t-marsh)"/>
    <path d="M440 318 C530 306 610 282 700 252 L800 250 L800 240 L700 244 C600 272 520 296 430 306 Z" fill="url(#t-marsh)"/>
    <!-- sandbanks: appear at low water -->
    <g id="t-banks" fill="#F1E6CF">
      <ellipse cx="230" cy="250" rx="70" ry="22"/>
      <ellipse cx="330" cy="190" rx="60" ry="16"/>
      <ellipse cx="420" cy="265" rx="55" ry="15"/>
      <ellipse cx="170" cy="200" rx="40" ry="12"/>
    </g>
    <!-- the Somme channel: always wet -->
    <path d="M800 228 C720 230 660 222 600 232 C520 246 470 262 400 238 C330 214 290 225 240 222 C190 219 150 228 110 225" fill="none" stroke="#6E98A7" stroke-width="10" stroke-linecap="round"/>
    <!-- water over the bay: opacity follows the tide -->
    <path id="t-water" d="M120 150 C220 120 330 120 430 140 C520 155 600 175 700 200 L800 205 L800 250 L700 262 C600 290 520 320 430 330 C320 345 220 330 120 300 Z" fill="#7FA7B5"/>
    <!-- walkers' crossing (low water only) -->
    <path id="t-cross" d="M470 150 C470 200 480 250 520 305" fill="none" stroke="#2B2420" stroke-width="2" stroke-dasharray="2 6" stroke-linecap="round"/>
    <!-- seals -->
    <g id="t-seals" fill="#6B6460">
      <ellipse cx="210" cy="246" rx="9" ry="4"/><ellipse cx="232" cy="252" rx="8" ry="3.5"/><ellipse cx="252" cy="244" rx="9" ry="4"/>
      <ellipse cx="160" cy="198" rx="8" ry="3.5"/><ellipse cx="180" cy="203" rx="7" ry="3"/>
    </g>
    <!-- land -->
    <path d="M120 150 C220 120 330 120 430 140 C520 155 600 175 700 200 L800 205 L800 0 L150 0 C140 50 125 100 120 150 Z" fill="#CFD6BF"/>
    <path d="M120 300 C220 330 320 345 430 330 C520 320 600 290 700 262 L800 250 L800 440 L60 440 C90 400 110 350 120 300 Z" fill="#CFD6BF"/>
    <!-- dunes / pine forest of Marquenterre -->
    <g fill="#9AA889"><circle cx="190" cy="105" r="10"/><circle cx="210" cy="112" r="8"/><circle cx="240" cy="104" r="11"/><circle cx="270" cy="110" r="9"/></g>
    <!-- birds (gather at the Marquenterre shore at high water) -->
    <g id="t-birds" fill="none" stroke="#2B2420" stroke-width="1.6" stroke-linecap="round">
      <path d="M180 80 q5 -5 10 0 q5 -5 10 0"/><path d="M215 66 q4 -4 8 0 q4 -4 8 0"/><path d="M250 86 q5 -5 10 0 q5 -5 10 0"/><path d="M290 70 q4 -4 8 0 q4 -4 8 0"/>
    </g>
    <!-- places -->
    <g font-family="Inter, system-ui, sans-serif" font-size="18" fill="#2B2420" font-weight="500">
      <circle cx="455" cy="146" r="5" fill="#A87567"/><text x="465" y="132">Le Crotoy</text>
      <text x="170" y="40" font-size="16" fill="#4B5A3F">Parc du Marquenterre</text>
      <circle cx="540" cy="312" r="5" fill="#A87567"/><text x="470" y="345">Saint-Valery-sur-Somme</text>
      <circle cx="128" cy="300" r="5" fill="#A87567"/><text x="20" y="335">Le Hourdel</text>
      <text x="330" y="372" font-size="16" fill="#4B5A3F">Cap Hornu</text>
      <text x="22" y="210" font-size="17" fill="#F4EFE6" font-style="italic">La Manche</text>
      <text x="700" y="232" font-size="16" fill="#F4EFE6" font-style="italic">Somme</text>
      <text x="570" y="410" font-size="15" fill="#4B5A3F">→ Abbeville · Bouillancourt</text>
    </g>
  </svg>

  <div class="tide-panel">
   <div class="tide-ctrl">
    <div class="tide-head">
      <p class="tide-phase" id="tide-phase">Laagwater</p>
      <p class="tide-time" id="tide-time">6 uur na hoogwater</p>
    </div>
    <svg viewBox="0 0 300 60" class="tide-curve" aria-hidden="true">
      <path id="tide-curve" fill="none" stroke="#A87567" stroke-width="2"/>
      <line x1="0" y1="58" x2="300" y2="58" stroke="#E8DFD6"/>
      <circle id="tide-dot" r="5" fill="#2B2420"/>
    </svg>
    <label for="tide-range" class="sr-only">Uren na hoogwater</label>
    <input type="range" id="tide-range" min="0" max="12.4" step="0.05" value="6">
    <div class="tide-scale"><span>Hoogwater</span><span>Laagwater</span><span>Hoogwater</span></div>
    <button type="button" id="tide-play" class="btn-secondary text-sm !py-2 !px-4"><i class="fa-solid fa-play text-xs"></i> <span>Speel het getij af</span></button>
   </div>
   <div class="tide-info">
    <p class="tide-tip" id="tide-tip"></p>
    <p class="tide-note">Vereenvoudigde illustratie. De echte tijden van vandaag staan hierboven.</p>
  </div>
  </div>
</div>

{{fig:getij|Bij laagwater komen bij Le Hourdel geulen en zandplaten droog te liggen.}}

<h2>Wat doe je wanneer?</h2>
<ul>
  <li><strong>Rond hoogwater</strong> duwt het water de vogels naar de oever. Dat is het beste moment voor de kijkhutten van het <a href="../baie-de-somme-en-kust/">Parc du Marquenterre</a>, en voor de boulevard van Saint-Valery bij zonsondergang.</li>
  <li><strong>Bij afgaand tij</strong> komen de zandbanken droog en de zeehonden erop liggen. Rijd dan naar Le Hourdel.</li>
  <li><strong>Rond laagwater</strong> ligt de baai bijna droog. Dit is het moment voor zeehonden kijken, wandelen over het strand en de oversteek met een gids.</li>
  <li><strong>Bij opkomend tij</strong> moet je van het slik af. Het water komt snel en via geulen achter je langs.</li>
</ul>

<h2>Grote getijden en de coëfficiënt</h2>
<p>In Frankrijk wordt de kracht van het getij uitgedrukt in een <strong>coëfficiënt</strong> tussen 20 en 120. Hoe hoger het getal, hoe groter het verschil tussen eb en vloed. Onder de 70 heet het <em>morte-eau</em> (doodtij), daarboven <em>vive-eau</em> (springtij). Rond en boven de 100 spreken de Fransen van <em>grandes marées</em>. De baai loopt dan extra ver leeg en de vloed komt extra snel en hoog. Dat is spectaculair om vanaf de kade te zien, maar wees op het strand en de kwelders extra voorzichtig.</p>
<p class="note"><i class="fa-solid fa-triangle-exclamation"></i> Ga bij opkomend tij nooit de baai in, en steek nooit zonder gids over. Kijk voor vertrek naar de getijden en houd een ruime marge aan.</p>

<script>
(function () {
  var root = document.getElementById('tide'); if (!root) return;
  var P = 12.42;
  var range = document.getElementById('tide-range'), play = document.getElementById('tide-play');
  var water = document.getElementById('t-water'), banks = document.getElementById('t-banks'),
      seals = document.getElementById('t-seals'), birds = document.getElementById('t-birds'),
      cross = document.getElementById('t-cross'), dot = document.getElementById('tide-dot'),
      curve = document.getElementById('tide-curve'),
      phaseEl = document.getElementById('tide-phase'), timeEl = document.getElementById('tide-time'),
      tipEl = document.getElementById('tide-tip');
  function level(h) { return (Math.cos(2 * Math.PI * h / P) + 1) / 2; }
  var d = ''; for (var i = 0; i <= 60; i++) { var h = P * i / 60; d += (i ? 'L' : 'M') + (300 * i / 60).toFixed(1) + ' ' + (56 - 50 * level(h)).toFixed(1) + ' '; }
  curve.setAttribute('d', d);
  var phases = [
    { to: 1.5, name: 'Hoogwater', tip: 'De baai staat vol. De vogels worden naar de oever gedreven: ga naar de kijkhutten van het Parc du Marquenterre, of wandel over de boulevard van Saint-Valery.' },
    { to: 4.6, name: 'Afgaand tij', tip: 'Het water trekt zich terug en de eerste zandbanken vallen droog. Rijd nu naar Le Hourdel: de zeehonden gaan zo op de banken liggen.' },
    { to: 7.8, name: 'Laagwater', tip: 'De baai ligt bijna droog. De zeehonden liggen op de zandbanken, en dit is het moment voor de oversteek te voet, met een gids.' },
    { to: 10.9, name: 'Opkomend tij', tip: 'Het water komt terug, sneller dan je denkt. Ga op tijd van het slik af. Bij hele grote getijden rolt er soms een vloedgolf de baai in.' },
    { to: 99, name: 'Hoogwater', tip: 'De baai loopt weer vol. De vogels verzamelen zich langs de oever: een mooi moment voor het Parc du Marquenterre.' }
  ];
  function render(h) {
    var l = level(h);
    water.style.opacity = (0.08 + 0.92 * l).toFixed(3);
    banks.style.opacity = Math.max(0, Math.min(1, (0.75 - l) * 2.2)).toFixed(3);
    seals.style.opacity = Math.max(0, Math.min(1, (0.4 - l) * 4)).toFixed(3);
    cross.style.opacity = Math.max(0, Math.min(1, (0.25 - l) * 5)).toFixed(3);
    birds.style.opacity = Math.max(0, Math.min(1, (l - 0.6) * 3)).toFixed(3);
    dot.setAttribute('cx', (300 * h / P).toFixed(1)); dot.setAttribute('cy', (56 - 50 * l).toFixed(1));
    var p = phases.filter(function (x) { return h < x.to; })[0];
    phaseEl.textContent = p.name; tipEl.textContent = p.tip;
    var hh = Math.floor(h), mm = Math.round((h - hh) * 60); if (mm === 60) { hh++; mm = 0; }
    timeEl.textContent = (h < 0.05 ? 'Hoogwater' : hh + ' u ' + (mm < 10 ? '0' : '') + mm + ' na hoogwater');
  }
  range.addEventListener('input', function () { stop(); render(+range.value); });
  var timer = null;
  function stop() { if (timer) { clearInterval(timer); timer = null; play.querySelector('span').textContent = 'Speel het getij af'; play.querySelector('i').className = 'fa-solid fa-play text-xs'; } }
  play.addEventListener('click', function () {
    if (timer) { stop(); return; }
    play.querySelector('span').textContent = 'Pauzeer'; play.querySelector('i').className = 'fa-solid fa-pause text-xs';
    timer = setInterval(function () { var v = (+range.value + 0.05) % P; range.value = v; render(v); }, 60);
  });
  render(+range.value);
})();
</script>
"""

TIDE = {
    "slug": "eb-en-vloed",
    "card_title": "Eb en vloed in de baai",
    "card_text": "Het getij van dit moment, hoog- en laagwater van vandaag en morgen, en een interactieve uitleg van wat je wanneer kunt doen.",
    "title": "Getijden Baai van de Somme: eb en vloed nu | Hirondelle",
    "h1": "Eb en vloed in de Baai van de Somme",
    "overline": "Regiogids · Getijden",
    "description": "Het getij in de Baai van de Somme nu: hoog- en laagwater van vandaag en morgen, plus het beste moment voor zeehonden, vogels en de oversteek.",
    "image": "images/regio-getij.svg",
    "image_alt": "Illustratie van golven in de Baie de Somme",
    "body": TIDE_BODY,
}
ARTICLES.insert(0, TIDE)

KALENDER_BODY = r"""
<p class="lead">Wat is er te doen als je hier bent, en waar moet je rekening mee houden? Kies een dag of je hele verblijf en zie in één oogopslag feestdagen, schoolvakanties, evenementen, brocantes en het tij.</p>

<div id="kalender" class="kal" hidden>
  <div class="kal-head">
    <button type="button" data-kal-prev aria-label="Vorige maand">‹</button>
    <select class="kal-month" aria-label="Kies maand en jaar"></select>
    <button type="button" data-kal-next aria-label="Volgende maand">›</button>
  </div>
  <div class="kal-week" aria-hidden="true"><span>ma</span><span>di</span><span>wo</span><span>do</span><span>vr</span><span>za</span><span>zo</span></div>
  <div class="kal-grid"></div>
  <p class="kal-legend"><span><i class="kal-key is-feest"></i>Feestdag</span><span><i class="kal-key is-school"></i>Schoolvakantie</span><span><i class="kal-dot kal-dag"></i>Bijzondere dag</span><span><i class="kal-dot kal-event"></i>Evenement</span><span><i class="kal-dot kal-brocante"></i>Brocante</span><span><i class="kal-dot kal-tij"></i>Extra hoog water</span></p>
  <div class="kal-result" aria-live="polite">
    <div class="kal-result-head"><p class="kal-heading"></p><button type="button" data-kal-reset hidden>Wis keuze</button></div>
    <p class="kal-hint"></p>
    <p class="kal-water" hidden></p>
    <ul class="kal-list"></ul>
  </div>
</div>
<noscript><p class="note">Zet JavaScript aan om de kalender te zien. De openingstijden hieronder gelden altijd.</p></noscript>
<script src="../../js/kalender.js?v=20270107" data-root="../../" defer></script>

<h2>De grote dagen op een rij</h2>
<p>Dit zijn de Franse feestdagen en bijzondere dagen van het komende halfjaar. Tik op een dag om te zien wat er open is en wat je kunt verwachten. Kom je later? Kies dan je maand in de kalender hierboven.</p>
<ul id="kal-overzicht" class="kal-overview"></ul>

<h2>Wanneer is wat dicht?</h2>
<p>Franse openingstijden zijn anders dan in Nederland. Dit is het vaste ritme van de week:</p>
<div class="kal-table"><table>
  <thead><tr><th scope="col">Wanneer</th><th scope="col">Wat kun je verwachten</th></tr></thead>
  <tbody>
    <tr><th scope="row">Tussen de middag</th><td>Kleinere winkels, postkantoren en gemeentehuizen sluiten vaak van ongeveer 12:00 tot 14:00. Dat is precies de tijd waarop je kunt lunchen.</td></tr>
    <tr><th scope="row">Na 14:00</th><td>Restaurantkeukens zijn meestal dicht tot een uur of zeven. Een bakker of <em>brasserie</em> is dan je redding.</td></tr>
    <tr><th scope="row">Zondag</th><td>Supermarkten zijn meestal alleen ’s ochtends open, tot uiterlijk rond 13:00. De meeste andere winkels zijn dicht.</td></tr>
    <tr><th scope="row">Maandag</th><td>Veel kleine winkels, bakkers en restaurants hebben hun vrije dag. Supermarkten zijn open.</td></tr>
    <tr><th scope="row">1 mei</th><td>De enige dag waarop bijna alles dicht is, ook supermarkten. Doe je boodschappen de dag ervoor.</td></tr>
    <tr><th scope="row">Andere feestdagen</th><td>Supermarkten zijn soms alleen ’s ochtends open, veel andere winkels zijn dicht.</td></tr>
  </tbody>
</table></div>

<h2>Handig als alles dicht is</h2>
<ul>
  <li><strong>Tanken</strong>: bij veel supermarkten kun je dag en nacht met je pinpas tanken.</li>
  <li><strong>Apotheek</strong>: op zondag en ’s nachts is er altijd een dienstdoende apotheek (<em>pharmacie de garde</em>). Bel 3237 of kijk op de deur van een apotheek.</li>
  <li><strong>Noodgevallen</strong>: bel 112.</li>
  <li><strong>Aankomst op zondag of een feestdag?</strong> Neem eten voor de eerste avond en het ontbijt mee.</li>
</ul>

<h2>Schoolvakanties in Frankrijk</h2>
<p>Frankrijk heeft drie vakantiezones. In de winter en het voorjaar hebben die om de beurt vrij. De Somme hoort bij <strong>zone B</strong>, Parijs bij <strong>zone C</strong>. Als een van die twee vrij is, is het aan de kust merkbaar drukker. In juli en augustus en rond Allerheiligen heeft heel Frankrijk tegelijk vakantie.</p>

<p class="note">Openingstijden verschillen per winkel en evenementen kunnen verschuiven. Controleer ze voor vertrek. Bronnen: <a href="https://www.education.gouv.fr/calendrier-scolaire-100148" target="_blank" rel="noopener">Franse ministerie van Onderwijs</a>, <a href="https://www.service-public.gouv.fr/particuliers/vosdroits/F2405" target="_blank" rel="noopener">Service-Public</a>, <a href="https://brocabrac.fr/80/" target="_blank" rel="noopener">Brocabrac</a> en de organisatoren. Meer over het tij lees je bij <a href="../eb-en-vloed/">Eb en vloed in de baai</a>.</p>
"""

KALENDER = {
    "slug": "kalender",
    "card_title": "Kalender: feestdagen en evenementen",
    "card_text": "Kies je data en zie wat er speelt: Franse feestdagen, schoolvakanties, evenementen, brocantes en wanneer winkels dicht zijn.",
    "title": "Evenementen Baai van de Somme en feestdagen | Hirondelle",
    "h1": "Feestdagen, evenementen en openingstijden in de Baai van de Somme",
    "overline": "Regiogids · Kalender",
    "description": "Franse feestdagen, schoolvakanties, evenementen en brocantes rond de Baai van de Somme. En: wanneer zijn winkels in Frankrijk dicht?",
    "image": "images/regio-kalender.svg",
    "image_alt": "Illustratie van een kalender boven de Baie de Somme",
    "body": KALENDER_BODY,
}
ARTICLES.insert(1, KALENDER)


LINKS = [
    ("Toeristenbureau Baie de Somme", "https://www.tourisme-baiedesomme.fr/", "Activiteiten, restaurants en gidsen, ook in het Nederlands. Kantoren in Saint-Valery, Cayeux en Abbeville."),
    ("Somme Tourisme", "https://www.somme-tourisme.com/", "Toerisme voor het hele departement, in het Frans en Engels."),
    ("Chemin de Fer de la Baie de Somme", "https://www.chemindefer-baiedesomme.fr/", "Dienstregeling en tickets van het stoomtreintje."),
    ("Parc du Marquenterre", "https://www.parcdumarquenterre.fr/", "Openingstijden en begeleide vogeltochten."),
    ("Getijden (SHOM)", "https://maree.shom.fr/", "Officiële getijdentabellen voor de Franse kust."),
    ("La Vélomaritime", "https://www.lavelomaritime.fr/", "Fietsroute langs de kust, per etappe."),
    ("Amiens Tourisme", "https://www.amiens-tourisme.com/", "Kathedraal, hortillonnages en rondvaarten."),
    ("Brocabrac Somme", "https://brocabrac.fr/80/", "Agenda van brocantes en vide-greniers in de Somme."),
    ("Huisje Trijntje", "https://huisjetrijntje.nl/", "Vakantiehuis van vrienden in de regio, met eigen tips over de kust."),
]

DISTANCES = [
    ("Abbeville", "ca. 11 km"),
    ("Saint-Valery-sur-Somme", "ca. 19 km"),
    ("Le Crotoy", "ca. 23 km"),
    ("Le Hourdel (zeehonden)", "ca. 25 km"),
    ("Ault & Bois de Cise", "ca. 25 km"),
    ("Mers-les-Bains / Le Tréport", "ca. 30 km"),
    ("Parc du Marquenterre", "ca. 38 km"),
    ("Amiens", "ca. 60 km"),
]


# --------------------------------------------------------------------------
# Foto's: Wikimedia Commons, lokaal opgeslagen als WebP in images/regio/, met naamsvermelding.
# key: (pad op Commons, alt-tekst, maker, licentie)
# --------------------------------------------------------------------------
WM = "https://thumb.wikimedia.org/wikipedia/commons/thumb/"
PHOTOS = {
    "hub":     ("c/c5/Baie_de_somme.jpg", "De Baie de Somme bij laagwater in gouden avondlicht", "Lebribri", "CC BY-SA 3.0"),
    "baie":    ("f/f4/Baie_de_Somme_%C3%A0_mar%C3%A9e_basse.jpg", "De Baie de Somme bij laagwater, met Le Crotoy op de achtergrond", "Madame29D", "CC BY-SA 4.0"),
    "seals":   ("d/d6/Phoques_veaux_marins_2.JPG", "Gewone zeehonden op een zandbank in de Baie de Somme", "Ibex73", "CC BY-SA 4.0"),
    "train":   ("9/97/Gare_de_Morlay_CFBS_2021.jpg", "Stoomtrein van de Chemin de Fer de la Baie de Somme bij halte Morlay", "Didier Duforest", "CC BY-SA 4.0"),
    "marq":    ("0/09/Spatule_blanche_DSC4548_%2850814986492%29.jpg", "Lepelaar in ondiep water", "Pierre-Marie Epiney", "CC BY-SA 2.0"),
    "ault":    ("3/3b/Ault_Falaises_02.jpg", "De witte krijtrotsen bij Ault", "Zairon", "CC BY-SA 4.0"),
    "mers":    ("6/6e/Villas_%28Mers-les-Bains%29_%282%29.jpg", "Kleurrijke Belle Époque-villa's in Mers-les-Bains", "Gzen92", "CC BY-SA 4.0"),
    "henson":  ("f/fa/Transhenson_2014_%28140177233%29.jpeg", "Henson-paarden tijdens de Trans'Henson", "Nicolas Torquet", "CC BY-SA 3.0"),
    "getij":   ("1/11/Le_Hourdel%2C_mar%C3%A9e_basse_-_002.jpg", "Geulen en zandplaten bij Le Hourdel bij laagwater", "Paul.schrepfer", "CC BY-SA 4.0"),
    "amiens":  ("b/b9/Amiens_-_Place_Notre-Dame_-_ICE_Photocompilation_Viewing_Up_%26_South_on_West_Fa%C3%A7ade_of_la_Cath%C3%A9drale_Notre-Dame_d%E2%80%99Amiens.jpg", "Westgevel van de kathedraal Notre-Dame van Amiens", "Txllxt TxllxT", "CC BY-SA 4.0"),
    "vulfran": ("d/d9/Abbeville_%2880%29%2C_coll%C3%A9giale_Saint-Vulfran%2C_fa%C3%A7ade_occidentale%2C_parties_hautes_1.jpg", "De westgevel van de Collégiale Saint-Vulfran in Abbeville", "Pierre Poschadel", "CC BY-SA 4.0"),
    "hort":    ("c/ce/Amiens%2C_les_hortillonnages%2C_%2812%29.jpg", "Kanaal in de hortillonnages van Amiens", "Pierre André Leclercq", "CC BY-SA 4.0"),
    "fiets":   ("0/02/Conchil-le-Temple%2CAuthie%2Cpasserelle%2C_Pont-%C3%A0-Cailloux_%281%29.jpg", "Fietsbrug over de Authie bij Conchil-le-Temple, ten noorden van de Baie de Somme", "APictche", "CC BY-SA 4.0"),
    "sal":     ("3/3b/Salicornia_europaea_MS_0802.JPG", "Zeekraal (salicorne)", "Marco Schmidt", "CC BY-SA 2.5"),
}


def photo_url(key, root="../../"):
    """Lokale, webgeoptimaliseerde kopie (images/regio/<key>.webp) van de Commons-foto."""
    return f"{root}images/regio/{key}.webp"


def photo_page(key):
    return "https://commons.wikimedia.org/wiki/File:" + PHOTOS[key][0].rsplit('/', 1)[1]


LICENSE_URLS = {
    "CC BY-SA 2.0": "https://creativecommons.org/licenses/by-sa/2.0/deed.nl",
    "CC BY-SA 2.5": "https://creativecommons.org/licenses/by-sa/2.5/deed.nl",
    "CC BY-SA 3.0": "https://creativecommons.org/licenses/by-sa/3.0/deed.nl",
    "CC BY-SA 4.0": "https://creativecommons.org/licenses/by-sa/4.0/deed.nl",
}


def photo_credit(key, short=False):
    _, _, artist, lic = PHOTOS[key]
    return (f'Foto: <a href="{photo_page(key)}" target="_blank" rel="noopener">{artist}</a> via Wikimedia Commons, '
            f'<a href="{LICENSE_URLS[lic]}" target="_blank" rel="noopener license">{lic}</a>')


def img_src(image, root):
    """'@key' -> Wikimedia URL, anders lokaal pad relatief aan root."""
    return photo_url(image[1:], root) if image.startswith("@") else root + image


def img_abs(image):
    return f"{SITE}/images/regio/{image[1:]}.webp" if image.startswith("@") else f"{SITE}/{image}"


def img_alt(image, fallback):
    return PHOTOS[image[1:]][1] if image.startswith("@") else fallback


def fig(key, caption):
    _, alt, _, _ = PHOTOS[key]
    return (f'<figure class="regio-fig"><img src="{photo_url(key)}" alt="{alt}" loading="lazy" '
            f'width="1280" height="853">'
            f'<figcaption>{caption} <span class="credit">{photo_credit(key)}</span></figcaption></figure>')

# --------------------------------------------------------------------------
# Template
# --------------------------------------------------------------------------

def nav_links(root, explicit_index):
    home = root + ("index.html" if explicit_index else "")
    regio = root + "regio/" + ("index.html" if explicit_index else "")
    return home, regio


def page(*, depth, slug_path, title, h1, overline, description, image, image_alt,
         main_html, breadcrumb, explicit_index, article=False,
         section="regio", article_ld=None):
    root = "../" * depth
    home, regio_url = nav_links(root, explicit_index)
    getij_url = root + "regio/eb-en-vloed/" + ("index.html" if explicit_index else "")
    canonical = f"{SITE}/{slug_path}"
    og_image = img_abs(image)
    image_alt = img_alt(image, image_alt)
    hero_src = img_src(image, root)
    hero_credit = (f'<p class="hero-credit">{photo_credit(image[1:])}</p>' if image.startswith("@") else "")

    ld = [{
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": name, "item": f"{SITE}/{url}"}
            for i, (name, url) in enumerate(breadcrumb)
        ],
    }]
    if article:
        ld.append({
            "@context": "https://schema.org",
            "@type": "Article",
            "headline": h1,
            "description": description,
            "image": og_image,
            "inLanguage": "nl",
            "dateModified": TODAY,
            "author": {"@type": "Organization", "name": "Vakantiehuis Hirondelle"},
            "publisher": {"@type": "Organization", "name": "Vakantiehuis Hirondelle", "url": SITE + "/"},
            "mainEntityOfPage": canonical,
            "about": {"@id": f"{SITE}/#lodging"},
            **(article_ld or {}),
        })

    crumbs = []
    for i, (name, url) in enumerate(breadcrumb):
        if i == len(breadcrumb) - 1:
            crumbs.append(f'<span aria-current="page" class="text-ink">{name}</span>')
        else:
            href = root + url
            if explicit_index and (href.endswith("/") or href == root):
                href += "index.html"
            if href == "":
                href = "./"
            crumbs.append(f'<a href="{href}" class="hover:text-clay-700">{name}</a>')
    if section == "blog" and article:
        crumbs.pop()  # de titel staat er direct onder
    crumbs_html = ' <span aria-hidden="true">/</span> '.join(crumbs)

    def anchor(a):
        return f"{home}#{a}"

    def active(name):
        return " text-clay-700" if section == name else ""

    # Bij blogfoto's staat de kop lager, zodat datum en kruimelpad leesbaar blijven.
    overlap = "-mt-12" if section == "blog" and article else "-mt-24 md:-mt-28"
    blog_url = root + "blog/" + ("index.html" if explicit_index else "")
    blog_nav = blog_nav_mobile = ""
    if BLOG_POSTS:
        blog_nav = f'\n        <a href="{blog_url}" class="nav-link{active("blog")}">Blog</a>'
        blog_nav_mobile = (f'\n      <a href="{blog_url}" class="font-serif text-4xl text-ink hover:text-clay-700" '
                           f'data-close-menu>Blog</a>')

    return f"""<!DOCTYPE html>
<html lang="nl">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <meta name="description" content="{description}">
  <link rel="canonical" href="{canonical}">
  <meta name="robots" content="index,follow,max-image-preview:large">

  <link rel="icon" type="image/png" sizes="32x32" href="{root}images/favicon-b-32x32.png">
  <link rel="apple-touch-icon" href="{root}images/favicon-b-32x32.png">
  <meta name="theme-color" content="#FAF7F2">

  <meta property="og:type" content="{'article' if article else 'website'}">
  <meta property="og:url" content="{canonical}">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{description}">
  <meta property="og:image" content="{og_image}">
  <meta property="og:image:alt" content="{image_alt}">
  <meta property="og:locale" content="nl_NL">
  <meta property="og:site_name" content="Vakantiehuis Hirondelle">
  <meta name="twitter:card" content="summary_large_image">

  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@400;500;600&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
  <link rel="preload" as="style" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css" integrity="sha512-iecdLmaskl7CVkqkXNQ/ZH/XLlvWZOJyj7Yy7tcenmpD1ypASozpmT/E0iPtmFIB46ZmdtAc9eNBvH0H/ZpiBw==" crossorigin="anonymous" onload="this.onload=null;this.rel='stylesheet'">
  <noscript><link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css" integrity="sha512-iecdLmaskl7CVkqkXNQ/ZH/XLlvWZOJyj7Yy7tcenmpD1ypASozpmT/E0iPtmFIB46ZmdtAc9eNBvH0H/ZpiBw==" crossorigin="anonymous"></noscript>

  <link rel="stylesheet" href="{root}css/tailwind.css?v={ASSET_VERSION}">

  <script type="application/ld+json">
{json.dumps(ld, ensure_ascii=False, indent=2)}
  </script>
</head>

<body>
  <!-- Generated by scripts/build-regio.py — edit there, not here. -->
  <header id="site-header" class="fixed top-0 inset-x-0 z-40 bg-cream/80 backdrop-blur-md border-b border-border">
    <div class="container-page flex items-center justify-between h-16 md:h-20">
      <a href="{home}" class="flex items-center gap-2 group">
        <img src="{root}images/zwaluw.png" alt="" class="w-7 h-7 md:w-8 md:h-8 object-contain">
        <span class="font-serif text-2xl md:text-3xl text-ink group-hover:text-clay-700 transition-colors">Hirondelle</span>
      </a>
      <a href="{getij_url}" class="getij-badge" data-getij-badge hidden>
        <svg viewBox="0 0 24 24" width="22" height="22" class="gb-icon" aria-hidden="true"><defs><clipPath id="gb-clip"><circle cx="12" cy="12" r="10"/></clipPath></defs><circle cx="12" cy="12" r="10" fill="#fff"/><g clip-path="url(#gb-clip)"><g class="gb-water" transform="translate(0 12)"><path class="gb-wave" d="M-24 2 q3 -2.5 6 0 t6 0 t6 0 t6 0 t6 0 t6 0 t6 0 t6 0 t6 0 V30 H-24 Z" fill="#7FA7B5"/></g></g><circle cx="12" cy="12" r="10" fill="none" stroke="#A87567" stroke-width="1.5"/></svg>
        <span class="gb-arrow" aria-hidden="true"></span><span class="gb-text"></span>
      </a>
      <nav class="hidden lg:flex items-center gap-5 xl:gap-8" aria-label="Hoofdnavigatie">
        <a href="{anchor('huis')}" class="nav-link">Huis</a>
        <a href="{regio_url}" class="nav-link{active('regio')}">Regio</a>{blog_nav}
        <a href="{anchor('beschikbaarheid')}" class="nav-link">Prijzen</a>
        <a href="{anchor('beoordelingen')}" class="nav-link">Beoordelingen</a>
        <a href="{anchor('faq')}" class="nav-link">FAQ</a>
        <a href="{anchor('contact')}" class="nav-link">Contact</a>
        <a href="{anchor('boeken')}" class="btn-primary !py-2 !px-5 text-sm whitespace-nowrap">Boek nu</a>
      </nav>
      <button id="menu-open" type="button" class="lg:hidden inline-flex items-center justify-center w-10 h-10 text-ink hover:text-clay-700" aria-label="Menu openen" aria-controls="mobile-menu" aria-expanded="false">
        <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><line x1="3" y1="7" x2="21" y2="7"></line><line x1="3" y1="12" x2="21" y2="12"></line><line x1="3" y1="17" x2="21" y2="17"></line></svg>
      </button>
    </div>
  </header>

  <div id="mobile-menu" class="fixed inset-0 z-50 bg-cream hidden flex-col" role="dialog" aria-modal="true" aria-label="Mobiel menu">
    <div class="container-page flex items-center justify-between h-16 shrink-0 relative z-10">
      <a href="{home}" class="flex items-center gap-2" data-close-menu>
        <img src="{root}images/zwaluw.png" alt="" class="w-7 h-7 object-contain">
        <span class="font-serif text-2xl text-ink">Hirondelle</span>
      </a>
      <button id="menu-close" type="button" class="inline-flex items-center justify-center w-10 h-10 text-ink hover:text-clay-700" aria-label="Menu sluiten">
        <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><line x1="6" y1="6" x2="18" y2="18"></line><line x1="6" y1="18" x2="18" y2="6"></line></svg>
      </button>
    </div>
    <nav class="container-page flex-1 flex flex-col justify-center gap-6" aria-label="Mobiele navigatie">
      <a href="{anchor('huis')}" class="font-serif text-4xl text-ink hover:text-clay-700" data-close-menu>Huis</a>
      <a href="{regio_url}" class="font-serif text-4xl text-ink hover:text-clay-700" data-close-menu>Regio</a>{blog_nav_mobile}
      <a href="{anchor('beschikbaarheid')}" class="font-serif text-4xl text-ink hover:text-clay-700" data-close-menu>Prijzen</a>
      <a href="{anchor('beoordelingen')}" class="font-serif text-4xl text-ink hover:text-clay-700" data-close-menu>Beoordelingen</a>
      <a href="{anchor('faq')}" class="font-serif text-4xl text-ink hover:text-clay-700" data-close-menu>FAQ</a>
      <a href="{anchor('contact')}" class="font-serif text-4xl text-ink hover:text-clay-700" data-close-menu>Contact</a>
      <a href="{anchor('boeken')}" class="btn-primary mt-6 self-start" data-close-menu>Boek nu</a>
    </nav>
  </div>

  <main class="pt-16 md:pt-20">
    <section class="border-b border-border">
      <div class="relative w-full h-[38vh] min-h-[260px] max-h-[440px] overflow-hidden">
        <img src="{hero_src}" alt="{image_alt}" class="absolute inset-0 w-full h-full object-cover" fetchpriority="high">
        {hero_credit}
        <div class="absolute inset-0 bg-gradient-to-t from-cream via-cream/40 to-transparent"></div>
      </div>
      <div class="container-page {overlap} relative pb-10 md:pb-14">
        <nav aria-label="Kruimelpad" class="text-xs text-muted mb-4">{crumbs_html}</nav>
        <p class="overline mb-3">{overline}</p>
        <h1 class="text-4xl md:text-6xl max-w-3xl">{h1}</h1>
      </div>
    </section>

{main_html}

    <section class="section border-t border-border bg-white">
      <div class="container-page text-center max-w-2xl">
        <p class="overline mb-3">Logeren in de regio</p>
        <h2 class="text-3xl md:text-4xl mb-4">Uitvalsbasis: Vakantiehuis Hirondelle</h2>
        <p class="text-muted mb-8">Een sfeervolle fermette voor 4 personen in Bouillancourt, met tuin, open haard en wifi. Op zo'n 20 minuten van de Baai van de Somme en de krijtrotsen.</p>
        <div class="flex flex-col sm:flex-row gap-3 justify-center">
          <a href="{anchor('boeken')}" class="btn-primary">Beschikbaarheid & boeken</a>
          <a href="{anchor('huis')}" class="btn-secondary">Bekijk het huis</a>
        </div>
      </div>
    </section>
  </main>

  <footer class="bg-ink py-12">
    <div class="container-page flex flex-col items-center gap-6">
      <a href="{home}" class="flex items-center gap-2 group">
        <img src="{root}images/zwaluw.png" alt="" class="w-6 h-6 object-contain opacity-50 group-hover:opacity-80 transition">
        <span class="font-serif text-2xl text-cream/80 group-hover:text-cream transition">Hirondelle</span>
      </a>
      <div class="flex items-center gap-4">
        <a href="https://www.instagram.com/fermette_hirondelles" target="_blank" rel="noopener" aria-label="Instagram" class="w-9 h-9 flex items-center justify-center rounded-full border border-cream/20 text-cream/50 hover:text-cream hover:border-cream/50 transition"><i class="fa-brands fa-instagram text-sm"></i></a>
        <a href="https://www.facebook.com/fermette.hirondelles" target="_blank" rel="noopener" aria-label="Facebook" class="w-9 h-9 flex items-center justify-center rounded-full border border-cream/20 text-cream/50 hover:text-cream hover:border-cream/50 transition"><i class="fa-brands fa-facebook-f text-sm"></i></a>
      </div>
      <p class="text-xs text-cream/30 text-center">
        © <span id="current-year"></span> Vakantiehuis Hirondelle ·
        <button type="button" id="cookie-settings-link" class="hover:text-cream/60 transition underline-offset-2 hover:underline">Cookie-instellingen</button>
        · <a href="https://shanoomes.nl/" target="_blank" rel="noopener" class="hover:text-cream/60 transition">Powered by Shan</a>
      </p>
      <p class="text-center leading-relaxed max-w-md" style="font-size:10px;color:rgba(250,247,242,0.3)">
        Annonce d&rsquo;un particulier<br>
        Meubl&eacute; de tourisme d&eacute;clar&eacute; en mairie de Moyenneville (Cerfa 14004).
      </p>
    </div>
  </footer>

  <div id="cookie-banner" class="hidden fixed inset-x-4 bottom-4 md:inset-x-auto md:right-6 md:bottom-6 md:max-w-md z-[90] bg-white border border-border rounded-xl shadow-xl p-5" style="display:none" role="dialog" aria-label="Cookie-toestemming">
    <p class="font-serif text-xl text-ink mb-2">Cookies</p>
    <p class="text-sm text-muted leading-relaxed mb-4">We gebruiken graag Google Analytics om te zien hoe deze website wordt gebruikt — volledig anoniem en nooit voor advertenties. Je kunt dit altijd aanpassen onderaan de pagina.</p>
    <div class="flex flex-col sm:flex-row gap-2">
      <button type="button" id="cookie-accept" class="btn-primary text-sm !py-2.5 !px-4 flex-1">Accepteren</button>
      <button type="button" id="cookie-reject" class="btn-secondary text-sm !py-2.5 !px-4 flex-1">Weigeren</button>
    </div>
  </div>

  <script src="{root}js/getij.js?v={ASSET_VERSION}" data-root="{root}" defer></script>
  <script>
    document.getElementById('current-year').textContent = new Date().getFullYear();
    (function () {{
      const KEY = 'cookieConsent', GA_ID = 'G-EZVGEG2ELE';
      const banner = document.getElementById('cookie-banner');
      function show() {{ banner.style.display = ''; banner.classList.remove('hidden'); }}
      function hide() {{ banner.style.display = 'none'; banner.classList.add('hidden'); }}
      function loadGA() {{
        if (window.__gaLoaded) return; window.__gaLoaded = true;
        const s = document.createElement('script'); s.async = true;
        s.src = 'https://www.googletagmanager.com/gtag/js?id=' + GA_ID; document.head.appendChild(s);
        window.dataLayer = window.dataLayer || [];
        function gtag(){{ dataLayer.push(arguments); }} window.gtag = gtag;
        gtag('js', new Date()); gtag('config', GA_ID, {{ anonymize_ip: true }});
      }}
      function get() {{ try {{ return localStorage.getItem(KEY); }} catch (e) {{ return null; }} }}
      function set(v) {{ try {{ localStorage.setItem(KEY, v); }} catch (e) {{}} }}
      document.getElementById('cookie-accept').addEventListener('click', function () {{ set('yes'); hide(); loadGA(); }});
      document.getElementById('cookie-reject').addEventListener('click', function () {{ set('no'); hide(); }});
      document.getElementById('cookie-settings-link').addEventListener('click', show);
      const c = get(); if (c === 'yes') loadGA(); else if (c !== 'no') show();
    }})();
    (function () {{
      const openBtn = document.getElementById('menu-open'), closeBtn = document.getElementById('menu-close');
      const menu = document.getElementById('mobile-menu');
      function open() {{ menu.classList.remove('hidden'); menu.classList.add('flex'); openBtn.setAttribute('aria-expanded', 'true'); document.body.style.overflow = 'hidden'; }}
      function close() {{ menu.classList.add('hidden'); menu.classList.remove('flex'); openBtn.setAttribute('aria-expanded', 'false'); document.body.style.overflow = ''; }}
      openBtn.addEventListener('click', open); closeBtn.addEventListener('click', close);
      menu.querySelectorAll('[data-close-menu]').forEach(el => el.addEventListener('click', close));
      document.addEventListener('keydown', e => {{ if (e.key === 'Escape' && !menu.classList.contains('hidden')) close(); }});
    }})();
  </script>
</body>
</html>
"""


def fix_links(html, explicit_index):
    """In preview mode, make directory links explicit (…/ -> …/index.html)."""
    if not explicit_index:
        return html
    import re
    return re.sub(r'href="(\.\./[a-z\-/]*?/)"', lambda m: f'href="{m.group(1)}index.html"', html)


def hub_main(explicit_index):
    cards = []
    t_href = f"{TIDE['slug']}/" + ("index.html" if explicit_index else "")
    feature = f"""
        <a href="{t_href}" class="group grid md:grid-cols-2 bg-white border border-border rounded-xl overflow-hidden hover:shadow-md transition-shadow mb-6">
          <div class="overflow-hidden bg-[#7FA7B5]"><img src="../{TIDE['image']}" alt="{TIDE['image_alt']}" loading="lazy" width="600" height="360" class="w-full h-full min-h-[220px] object-cover transition-transform duration-300 group-hover:scale-105"></div>
          <div class="p-6 md:p-10 flex flex-col justify-center">
            <p class="overline mb-3">Interactief</p>
            <h2 class="font-serif text-3xl leading-snug mb-3 group-hover:text-clay-700">{TIDE['card_title']}</h2>
            <p class="text-muted leading-relaxed">{TIDE['card_text']}</p>
            <span class="mt-6 text-sm font-medium text-ink inline-flex items-center gap-2">Bekijk het getij <i class="fa-solid fa-arrow-right text-xs"></i></span>
          </div>
        </a>"""
    for a in ARTICLES:
        if a is TIDE:
            continue
        href = f"{a['slug']}/" + ("index.html" if explicit_index else "")
        cards.append(f"""
          <a href="{href}" class="group flex flex-col bg-white border border-border rounded-xl overflow-hidden hover:shadow-md transition-shadow">
            <div class="overflow-hidden"><img src="{img_src(a['image'], '../')}" alt="{img_alt(a['image'], a['image_alt'])}" loading="lazy" width="528" height="320" class="w-full aspect-[5/3] object-cover transition-transform duration-300 group-hover:scale-105"></div>
            <div class="p-6 flex flex-col flex-1">
              <h2 class="font-serif text-2xl leading-snug mb-2 group-hover:text-clay-700">{a['card_title']}</h2>
              <p class="text-sm text-muted leading-relaxed flex-1">{a['card_text']}</p>
              <span class="mt-5 text-sm font-medium text-ink inline-flex items-center gap-2">Lees meer <i class="fa-solid fa-arrow-right text-xs"></i></span>
            </div>
          </a>""")
    rows = "\n".join(
        f'<tr class="border-t border-border"><td class="py-2.5 pr-4">{n}</td><td class="py-2.5 text-right text-muted whitespace-nowrap">{d}</td></tr>'
        for n, d in DISTANCES
    )
    links = "\n".join(
        f'<li><a href="{u}" target="_blank" rel="noopener" class="font-medium text-ink hover:text-clay-700 inline-flex items-center gap-2">{n} <i class="fa-solid fa-arrow-up-right-from-square text-[10px] text-muted"></i></a><p class="text-sm text-muted mt-1">{t}</p></li>'
        for n, u, t in LINKS
    )
    news = ""
    if BLOG_POSTS:
        items = "".join(
            f'<li class="border-t border-border"><a href="../blog/{p["slug"]}/{"index.html" if explicit_index else ""}" '
            f'class="group flex flex-col sm:flex-row sm:items-baseline gap-x-8 py-4">'
            f'<span class="text-sm text-muted sm:w-40 shrink-0">{nl_date(p["datum"])}</span>'
            f'<span class="font-serif text-2xl leading-snug group-hover:text-clay-700">{escape(p["titel"])}</span></a></li>'
            for p in BLOG_POSTS[:3]
        )
        news = f"""
    <section class="section border-t border-border">
      <div class="container-page">
        <p class="overline mb-3">Blog</p>
        <h2 class="text-3xl md:text-4xl mb-8">Nieuw op de blog</h2>
        <ul>{items}</ul>
      </div>
    </section>
"""
    return f"""
    <section class="section !pt-10">
      <div class="container-page">
        <p class="text-lg md:text-xl text-muted max-w-3xl mb-12 leading-relaxed">
          Vakantiehuis Hirondelle ligt in Bouillancourt, een rustig dorpje in een groen dal in Picardië. Binnen een half uur rijden ben je aan de Baie de Somme, bij de krijtrotsen van Ault of in de middeleeuwse straatjes van Saint-Valery-sur-Somme. Hieronder vind je onze tips, ingedeeld per thema.
        </p>
{feature}
        <div class="grid grid-cols-1 sm:grid-cols-2 gap-6">{''.join(cards)}
        </div>
      </div>
    </section>
{news}
    <section class="section border-t border-border">
      <div class="container-page grid md:grid-cols-2 gap-12 items-start">
        <div>
          <p class="overline mb-3">Afstanden</p>
          <h2 class="text-3xl md:text-4xl mb-4">Hoe ver is het?</h2>
          <p class="text-muted leading-relaxed">Afstanden over de weg vanaf het huis, afgerond. Abbeville is de dichtstbijzijnde stad voor boodschappen. De kust bereik je in zo'n 20 minuten.</p>
        </div>
        <table class="w-full text-sm md:text-base">
          <tbody>
{rows}
          </tbody>
        </table>
      </div>
    </section>

    <section id="links" class="section border-t border-border">
      <div class="container-page">
        <p class="overline mb-3">Handige links</p>
        <h2 class="text-3xl md:text-4xl mb-8">Meer informatie over de regio</h2>
        <ul class="grid sm:grid-cols-2 lg:grid-cols-3 gap-x-10 gap-y-6">
{links}
        </ul>
      </div>
    </section>
"""


def render_body(body):
    return re.sub(r"\{\{fig:(\w+)\|([^}]*)\}\}", lambda m: fig(m.group(1), m.group(2)), body)


def article_main(a, explicit_index):
    others = [o for o in ARTICLES if o["slug"] != a["slug"]]
    links = "".join(
        f'<li><a href="../{o["slug"]}/{"index.html" if explicit_index else ""}" class="text-ink hover:text-clay-700 font-medium">{o["card_title"]}</a></li>'
        for o in others
    )
    hub = "../" + ("index.html" if explicit_index else "")
    return f"""
    <section class="section !pt-10">
      <div class="container-page grid lg:grid-cols-[minmax(0,1fr)_260px] gap-12 lg:gap-16">
        <article class="prose-regio max-w-[68ch]">
{render_body(a['body'])}
          <p class="text-xs text-muted mt-10">Laatst bijgewerkt: {TODAY}. Openingstijden en dienstregelingen veranderen per seizoen; controleer ze voor vertrek.</p>
        </article>
        <aside class="lg:sticky lg:top-28 self-start bg-white border border-border rounded-xl p-6">
          <p class="overline mb-3">Meer in de regiogids</p>
          <ul class="space-y-2 text-sm">{links}</ul>
          <a href="{hub}" class="mt-5 inline-flex items-center gap-2 text-sm text-muted hover:text-clay-700"><i class="fa-solid fa-arrow-left text-xs"></i> Alle regiotips</a>
        </aside>
      </div>
    </section>
"""


def write_page(path, html):
    """Schrijft alleen als er iets anders is dan de datum, zodat 'Laatst bijgewerkt' blijft kloppen."""
    def undated(text):
        return re.sub(r'(Laatst bijgewerkt: |"dateModified": ")\d{4}-\d\d-\d\d', r"\1", text)

    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            if undated(f.read()) == undated(html):
                return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(html)
    print("wrote", path)


def build(out_root, explicit_index):
    pages = []
    hub_html = page(
        depth=1, slug_path="regio/", title=HUB["title"], h1=HUB["h1"], overline=HUB["overline"],
        description=HUB["description"], image=HUB["image"], image_alt=HUB["image_alt"],
        main_html=hub_main(explicit_index),
        breadcrumb=[("Home", ""), ("Regio", "regio/")],
        explicit_index=explicit_index,
    )
    pages.append(("regio/index.html", hub_html))
    for a in ARTICLES:
        html = page(
            depth=2, slug_path=f"regio/{a['slug']}/", title=a["title"], h1=a["h1"], overline=a["overline"],
            description=a["description"], image=a["image"], image_alt=a["image_alt"],
            main_html=article_main(a, explicit_index),
            breadcrumb=[("Home", ""), ("Regio", "regio/"), (a["card_title"], f"regio/{a['slug']}/")],
            explicit_index=explicit_index, article=True,
        )
        pages.append((f"regio/{a['slug']}/index.html", fix_links(html, explicit_index)))
    for rel, html in pages:
        write_page(os.path.join(out_root, rel), html)
    return [rel for rel, _ in pages]


if __name__ == "__main__":
    repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if len(sys.argv) >= 3 and sys.argv[1] == "--preview":
        build(sys.argv[2], explicit_index=True)
    else:
        build(repo, explicit_index=False)
