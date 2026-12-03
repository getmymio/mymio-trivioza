"""Offline product scenarios. These amounts are game design inputs."""

from decimal import Decimal, ROUND_HALF_UP

from seed_content import LANGUAGES, LOCALES, TEXT


# Scenario multipliers, not exchange rates. Each denomination uses cents.
VALUE_SCALE = {
    'EUR': Decimal('1'), 'GBP': Decimal('0.86'), 'PLN': Decimal('4.35'),
    'SEK': Decimal('11.10'), 'USD': Decimal('1.08'), 'CAD': Decimal('1.48'),
    'CHF': Decimal('0.94'), 'MXN': Decimal('19.20'),
}
REGIONS = [
    *((language, *LOCALES[language]) for language in LANGUAGES),
    ('en', 'US', 'USD'), ('en', 'CA', 'CAD'), ('de', 'CH', 'CHF'), ('es', 'MX', 'MXN'),
]


CATALOG = {
    'groceries': (
        ('🍞', 285, 'Sourdough loaf (500 g)|Chleb na zakwasie (500 g)|Sauerteigbrot (500 g)|Pain au levain (500 g)|Pane a lievitazione naturale (500 g)|Surdegsbröd (500 g)|Pan de masa madre (500 g)'),
        ('🥛', 124, 'Whole milk (1 l)|Mleko pełne (1 l)|Vollmilch (1 l)|Lait entier (1 l)|Latte intero (1 l)|Standardmjölk (1 l)|Leche entera (1 l)'),
        ('🥚', 369, 'Free-range eggs (10)|Jaja z wolnego wybiegu (10 szt.)|Freilandeier (10 Stück)|Œufs plein air (10)|Uova da allevamento all’aperto (10)|Ägg från frigående höns (10 st)|Huevos camperos (10)'),
        ('🍎', 215, 'Apples (1 kg)|Jabłka (1 kg)|Äpfel (1 kg)|Pommes (1 kg)|Mele (1 kg)|Äpplen (1 kg)|Manzanas (1 kg)'),
        ('🍌', 162, 'Bananas (1 kg)|Banany (1 kg)|Bananen (1 kg)|Bananes (1 kg)|Banane (1 kg)|Bananer (1 kg)|Plátanos (1 kg)'),
        ('🧀', 449, 'Aged cheddar (200 g)|Dojrzewający cheddar (200 g)|Gereifter Cheddar (200 g)|Cheddar affiné (200 g)|Cheddar stagionato (200 g)|Lagrad cheddar (200 g)|Cheddar curado (200 g)'),
        ('🍝', 129, 'Dry spaghetti (500 g)|Makaron spaghetti (500 g)|Spaghetti (500 g)|Spaghettis secs (500 g)|Spaghetti secchi (500 g)|Torkad spaghetti (500 g)|Espaguetis secos (500 g)'),
        ('☕', 645, 'Medium-roast coffee (250 g)|Kawa średnio palona (250 g)|Kaffee mittlerer Röstung (250 g)|Café torréfaction moyenne (250 g)|Caffè a tostatura media (250 g)|Mellanrostat kaffe (250 g)|Café de tueste medio (250 g)'),
        ('🍯', 575, 'Blossom honey (350 g)|Miód kwiatowy (350 g)|Blütenhonig (350 g)|Miel de fleurs (350 g)|Miele millefiori (350 g)|Blomsterhonung (350 g)|Miel de flores (350 g)'),
        ('🍚', 254, 'Long-grain rice (1 kg)|Ryż długoziarnisty (1 kg)|Langkornreis (1 kg)|Riz long (1 kg)|Riso a chicco lungo (1 kg)|Långkornigt ris (1 kg)|Arroz de grano largo (1 kg)'),
        ('🐟', 789, 'Fresh salmon fillets (250 g)|Filety ze świeżego łososia (250 g)|Frische Lachsfilets (250 g)|Filets de saumon frais (250 g)|Filetti di salmone fresco (250 g)|Färska laxfiléer (250 g)|Filetes de salmón fresco (250 g)'),
        ('🫒', 912, 'Extra virgin olive oil (500 ml)|Oliwa extra virgin (500 ml)|Natives Olivenöl extra (500 ml)|Huile d’olive vierge extra (500 ml)|Olio extravergine di oliva (500 ml)|Extra jungfruolivolja (500 ml)|Aceite de oliva virgen extra (500 ml)'),
        ('🍫', 219, 'Dark chocolate (100 g)|Gorzka czekolada (100 g)|Zartbitterschokolade (100 g)|Chocolat noir (100 g)|Cioccolato fondente (100 g)|Mörk choklad (100 g)|Chocolate negro (100 g)'),
        ('🫐', 379, 'Blueberries (250 g)|Borówki (250 g)|Blaubeeren (250 g)|Myrtilles (250 g)|Mirtilli (250 g)|Blåbär (250 g)|Arándanos (250 g)'),
        ('🥣', 233, 'Plain yogurt (500 g)|Jogurt naturalny (500 g)|Naturjoghurt (500 g)|Yaourt nature (500 g)|Yogurt bianco (500 g)|Naturell yoghurt (500 g)|Yogur natural (500 g)'),
    ),
    'vehicles': (
        ('🚗', 1669000, 'Compact city car|Kompaktowy samochód miejski|Kompakter Stadtwagen|Citadine compacte|City car compatta|Kompakt stadsbil|Coche urbano compacto'),
        ('🚙', 2965000, 'Electric crossover|Elektryczny crossover|Elektro-Crossover|Crossover électrique|Crossover elettrico|Elektrisk crossover|Crossover eléctrico'),
        ('🚐', 3149000, 'Compact camper van|Kompaktowy kamper|Kompakter Campervan|Petit van aménagé|Camper compatto|Kompakt husbil|Furgoneta camper compacta'),
        ('🛻', 2645000, 'Used double-cab pickup|Używany pick-up z podwójną kabiną|Gebrauchter Doppelkabinen-Pickup|Pick-up double cabine d’occasion|Pick-up doppia cabina usato|Begagnad dubbelhyttspickup|Pickup de doble cabina usado'),
        ('🛵', 239500, 'Urban motor scooter|Miejski skuter|Stadtroller|Scooter urbain|Scooter urbano|Stadsskoter|Escúter urbano'),
        ('🏍️', 660000, 'Mid-size road motorcycle|Motocykl szosowy średniej klasy|Mittelklasse-Straßenmotorrad|Moto routière de moyenne cylindrée|Moto stradale di media cilindrata|Mellanstor landsvägsmotorcykel|Moto de carretera de media cilindrada'),
        ('🚲', 89900, 'Aluminium road bike|Aluminiowy rower szosowy|Aluminium-Rennrad|Vélo de route en aluminium|Bici da strada in alluminio|Landsvägscykel i aluminium|Bicicleta de carretera de aluminio'),
        ('🚲', 182900, 'Electric commuter bike|Elektryczny rower miejski|E-Pendlerfahrrad|Vélo électrique urbain|Bici elettrica da città|Elpendlarcykel|Bicicleta eléctrica urbana'),
        ('🛴', 39000, 'Folding electric scooter|Składana hulajnoga elektryczna|Klappbarer E-Scooter|Trottinette électrique pliante|Monopattino elettrico pieghevole|Hopfällbar elsparkcykel|Patinete eléctrico plegable'),
        ('🚲', 36900, 'Junior mountain bike|Młodzieżowy rower górski|Jugend-Mountainbike|VTT junior|Mountain bike da ragazzo|Mountainbike för ungdomar|Bicicleta de montaña juvenil'),
        ('🚗', 2384000, 'Hybrid family hatchback|Rodzinny hatchback z napędem hybrydowym|Familien-Hybrid-Kompaktwagen|Compacte familiale hybride|Compatta ibrida familiare|Familjehalvkombi med hybriddrift|Compacto familiar híbrido'),
        ('🚗', 1190000, 'Used station wagon|Używane kombi|Gebrauchter Kombi|Break d’occasion|Station wagon usata|Begagnad kombi|Familiar de segunda mano'),
        ('🚙', 2499900, 'All-wheel-drive utility SUV|Terenowy SUV z napędem 4×4|Allrad-SUV|SUV utilitaire à quatre roues motrices|SUV a trazione integrale|Fyrhjulsdriven SUV|SUV utilitario con tracción total'),
        ('🚗', 3250000, 'Two-seat convertible|Dwumiejscowy kabriolet|Zweisitziges Cabriolet|Cabriolet deux places|Cabriolet a due posti|Tvåsitsig cabriolet|Descapotable biplaza'),
        ('🚐', 2099500, 'Small delivery van|Mały samochód dostawczy|Kleiner Lieferwagen|Petite camionnette de livraison|Piccolo furgone da consegna|Liten distributionsbil|Furgoneta pequeña de reparto'),
    ),
    'electronics': (
        ('🎧', 11900, 'Wireless noise-cancelling headphones|Bezprzewodowe słuchawki z redukcją szumów|Kabellose Kopfhörer mit Geräuschunterdrückung|Casque sans fil antibruit|Cuffie wireless con cancellazione del rumore|Trådlösa brusreducerande hörlurar|Auriculares inalámbricos con cancelación de ruido'),
        ('🎤', 6900, 'Desktop USB microphone|Biurkowy mikrofon USB|USB-Tischmikrofon|Microphone USB de bureau|Microfono USB da scrivania|USB-mikrofon för skrivbord|Micrófono USB de escritorio'),
        ('🖥️', 22900, '27-inch computer monitor|Monitor komputerowy 27 cali|27-Zoll-Monitor|Écran d’ordinateur de 27 pouces|Monitor da 27 pollici|27-tumsskärm|Monitor de 27 pulgadas'),
        ('📷', 44900, 'Entry mirrorless camera body|Podstawowy bezlusterkowiec (korpus)|Spiegellose Einsteigerkamera (Gehäuse)|Boîtier hybride d’entrée de gamme|Corpo macchina mirrorless di base|Spegellöst kamerahus för nybörjare|Cuerpo de cámara sin espejo de iniciación'),
        ('⌨️', 8500, 'Compact mechanical keyboard|Kompaktowa klawiatura mechaniczna|Kompakte mechanische Tastatur|Clavier mécanique compact|Tastiera meccanica compatta|Kompakt mekaniskt tangentbord|Teclado mecánico compacto'),
        ('🖱️', 4900, 'Wireless gaming mouse|Bezprzewodowa mysz do gier|Kabellose Gamingmaus|Souris de jeu sans fil|Mouse wireless da gioco|Trådlös spelmus|Ratón inalámbrico para juegos'),
        ('📱', 32900, 'Mid-range smartphone|Smartfon średniej klasy|Mittelklasse-Smartphone|Smartphone de milieu de gamme|Smartphone di fascia media|Mobiltelefon i mellanklass|Teléfono de gama media'),
        ('💻', 64900, '14-inch everyday laptop|Laptop do pracy 14 cali|14-Zoll-Alltagslaptop|Ordinateur portable 14 pouces|Portatile da 14 pollici|14-tums bärbar dator för vardagsbruk|Portátil de uso diario de 14 pulgadas'),
        ('🔋', 3450, '20,000 mAh power bank|Powerbank 20 000 mAh|Powerbank mit 20.000 mAh|Batterie externe 20 000 mAh|Power bank da 20.000 mAh|Powerbank på 20 000 mAh|Batería externa de 20 000 mAh'),
        ('🎮', 5899, 'Wireless game controller|Bezprzewodowy kontroler do gier|Kabelloser Gamecontroller|Manette de jeu sans fil|Controller wireless|Trådlös spelkontroll|Mando inalámbrico'),
        ('🔊', 4490, 'Portable Bluetooth speaker|Przenośny głośnik Bluetooth|Tragbarer Bluetooth-Lautsprecher|Enceinte Bluetooth portable|Altoparlante Bluetooth portatile|Bärbar Bluetooth-högtalare|Altavoz Bluetooth portátil'),
        ('💾', 8900, 'Portable SSD (1 TB)|Przenośny dysk SSD (1 TB)|Tragbare SSD (1 TB)|SSD portable (1 To)|SSD portatile (1 TB)|Bärbar SSD (1 TB)|SSD portátil (1 TB)'),
        ('📹', 6490, '1080p USB webcam|Kamera internetowa USB 1080p|1080p-USB-Webcam|Webcam USB 1080p|Webcam USB 1080p|USB-webbkamera med 1080p|Cámara web USB 1080p'),
        ('📖', 14200, 'Six-inch e-reader|Czytnik e-booków 6 cali|E-Book-Reader mit 6 Zoll|Liseuse de 6 pouces|Lettore di e-book da 6 pollici|Sex tums e-boksläsare|Lector electrónico de 6 pulgadas'),
        ('⌚', 5490, 'Fitness activity band|Opaska sportowa|Fitnessarmband|Bracelet d’activité|Braccialetto per l’attività fisica|Aktivitetsarmband|Pulsera de actividad'),
    ),
    'collectibles': (
        ('🃏', 500, 'Fantasy card booster pack|Pakiet kart fantasy|Sammelkarten-Booster (Fantasy)|Booster de cartes fantastiques|Bustina di carte fantasy|Boosterpaket med fantasykort|Sobre de cartas de fantasía'),
        ('🃏', 3890, 'Foil fantasy promo card|Promocyjna karta fantasy z folią|Foil-Promokarte (Fantasy)|Carte promotionnelle brillante|Carta promozionale fantasy foil|Folierat fantasy-promokort|Carta promocional de fantasía brillante'),
        ('🃏', 11900, 'Sealed collector deck box set|Zapieczętowany zestaw talii kolekcjonerskiej|Versiegeltes Sammlerdeck-Set|Coffret de deck de collection scellé|Set da collezione sigillato|Förseglat samlarlekset|Colección sellada de mazos'),
        ('🏎️', 1490, 'Die-cast racing car (1:64)|Metalowy model auta wyścigowego (1:64)|Rennwagen-Modell aus Metall (1:64)|Voiture de course miniature en métal (1:64)|Modellino di auto da corsa in metallo (1:64)|Racerbilsmodell i metall (1:64)|Coche de carreras en miniatura (1:64)'),
        ('🦕', 1850, 'Collector dinosaur figurine|Kolekcjonerska figurka dinozaura|Dinosaurier-Sammlerfigur|Figurine de dinosaure de collection|Statuetta da collezione di dinosauro|Dinosauriesamlarfigur|Figura de dinosaurio coleccionable'),
        ('🚂', 6550, 'Model railway engine|Model kolejowy lokomotywy|Modelleisenbahn-Lok|Locomotive miniature|Locomotiva in scala|Modelljärnvägslok|Locomotora en miniatura'),
        ('📚', 2700, 'Illustrated album first edition|Ilustrowany album, pierwsze wydanie|Illustrierter Bildband, Erstausgabe|Album illustré en première édition|Volume illustrato in prima edizione|Illustrerat album i förstaupplaga|Álbum ilustrado en primera edición'),
        ('🪙', 1190, 'Commemorative coin in case|Moneta okolicznościowa w etui|Gedenkmünze in Schatulle|Pièce commémorative en coffret|Moneta commemorativa con astuccio|Minnesmynt i ask|Moneda conmemorativa en estuche'),
        ('📮', 1590, 'Vintage postage stamp sheet|Arkusz dawnych znaczków pocztowych|Bogen alter Briefmarken|Planche de timbres d’époque|Foglio di francobolli d’epoca|Ark med äldre frimärken|Hoja de sellos antiguos'),
        ('🎲', 1980, 'Engraved metal dice set|Grawerowany zestaw metalowych kości|Graviertes Metallwürfel-Set|Jeu de dés en métal gravé|Set di dadi in metallo inciso|Set med graverade metalltärningar|Juego de dados de metal grabado'),
        ('💿', 2790, 'Coloured vinyl soundtrack|Ścieżka dźwiękowa na kolorowym winylu|Soundtrack auf farbigem Vinyl|Bande originale sur vinyle coloré|Colonna sonora su vinile colorato|Soundtrack på färgad vinyl|Banda sonora en vinilo de color'),
        ('🎨', 2450, 'Numbered art print|Numerowany wydruk artystyczny|Nummerierter Kunstdruck|Estampe numérotée|Stampa d’arte numerata|Numrerat konsttryck|Lámina artística numerada'),
        ('🏀', 4400, 'Signed fictional team pennant|Podpisany proporczyk fikcyjnej drużyny|Signierter Wimpel eines fiktiven Teams|Fanion signé d’une équipe fictive|Gagliardetto firmato di una squadra immaginaria|Signerad vimpel från ett påhittat lag|Banderín firmado de un equipo ficticio'),
        ('🧸', 2590, 'Limited-edition plush fox|Limitowany pluszowy lis|Limitierter Plüschfuchs|Renard en peluche en édition limitée|Volpe di peluche in edizione limitata|Plyschräv i begränsad upplaga|Zorro de peluche de edición limitada'),
        ('🏠', 4300, 'Miniature wooden house kit|Zestaw drewnianego miniaturowego domu|Holzminiaturhaus-Bausatz|Kit de maison miniature en bois|Kit per casetta di legno in miniatura|Byggsats för miniatyrträhus|Kit de casa de madera en miniatura'),
    ),
    'home': (
        ('💡', 2290, 'LED desk lamp|Lampka biurkowa LED|LED-Schreibtischlampe|Lampe de bureau LED|Lampada da scrivania a LED|LED-skrivbordslampa|Lámpara de escritorio LED'),
        ('☕', 3490, 'French press coffee maker|Zaparzacz tłokowy do kawy|French-Press-Kaffeekanne|Cafetière à piston|Caffettiera a stantuffo|Presskanna för kaffe|Cafetera de émbolo'),
        ('🫖', 2790, 'Electric kettle (1.7 l)|Czajnik elektryczny (1,7 l)|Wasserkocher (1,7 l)|Bouilloire électrique (1,7 l)|Bollitore elettrico (1,7 l)|Vattenkokare (1,7 l)|Hervidor eléctrico (1,7 l)'),
        ('🧹', 8900, 'Cordless stick vacuum|Bezprzewodowy odkurzacz pionowy|Kabelloser Stielstaubsauger|Aspirateur-balai sans fil|Aspirapolvere a bastone senza fili|Sladdlös skaftdammsugare|Aspiradora escoba sin cable'),
        ('🪑', 16500, 'Adjustable office chair|Regulowany fotel biurowy|Verstellbarer Bürostuhl|Fauteuil de bureau réglable|Sedia da ufficio regolabile|Justerbar kontorsstol|Silla de oficina ajustable'),
        ('🌱', 1990, 'Indoor herb garden kit|Zestaw ziół do uprawy w domu|Kräutergarten-Set für drinnen|Kit de jardin d’herbes d’intérieur|Kit di erbe aromatiche da interno|Odlingsset för kryddor inomhus|Kit de hierbas aromáticas de interior'),
        ('🍳', 3790, 'Cast-iron frying pan (26 cm)|Patelnia żeliwna (26 cm)|Gusseisenpfanne (26 cm)|Poêle en fonte (26 cm)|Padella in ghisa (26 cm)|Gjutjärnspanna (26 cm)|Sartén de hierro fundido (26 cm)'),
        ('🧣', 3180, 'Woven sofa throw|Tkana narzuta na sofę|Gewebte Sofadecke|Plaid tissé pour canapé|Plaid da divano intrecciato|Vävd soffpläd|Manta tejida para sofá'),
        ('🧽', 1450, 'Reusable household cleaning set|Zestaw domowych akcesoriów do czyszczenia|Wiederverwendbares Reinigungsset|Kit de nettoyage réutilisable|Set riutilizzabile per la pulizia|Återanvändbart städset|Juego de limpieza reutilizable'),
        ('🪛', 4890, 'Compact household tool kit|Kompaktowy domowy zestaw narzędzi|Kompaktes Haushaltswerkzeug-Set|Petite boîte à outils pour la maison|Kit compatto di attrezzi domestici|Kompakt verktygssats för hemmet|Kit compacto de herramientas domésticas'),
        ('🫙', 2260, 'Glass food storage containers (4)|Szklane pojemniki na żywność (4 szt.)|Glas-Vorratsbehälter (4 Stück)|Boîtes alimentaires en verre (4)|Contenitori in vetro per alimenti (4)|Matbehållare i glas (4 st)|Recipientes de cristal para alimentos (4)'),
        ('🛏️', 4890, 'Cotton double duvet cover|Bawełniana poszwa na podwójną kołdrę|Baumwoll-Bettbezug für Doppelbett|Housse de couette double en coton|Copripiumino matrimoniale in cotone|Påslakan i bomull för dubbeltäcke|Funda nórdica doble de algodón'),
        ('🧸', 1260, 'Stacking wooden blocks|Drewniane klocki do układania|Holzstapelklötze|Cubes en bois à empiler|Blocchi di legno impilabili|Stapelbara träklossar|Bloques de madera apilables'),
        ('🖼️', 1840, 'Oak picture frame (30 × 40 cm)|Dębowa rama na zdjęcie (30 × 40 cm)|Eichenholzrahmen (30 × 40 cm)|Cadre en chêne (30 × 40 cm)|Cornice in rovere (30 × 40 cm)|Ekram (30 × 40 cm)|Marco de roble (30 × 40 cm)'),
        ('🕯️', 1230, 'Scented candle in glass|Świeca zapachowa w szkle|Duftkerze im Glas|Bougie parfumée en verre|Candela profumata in vetro|Doftljus i glas|Vela aromática en vaso'),
    ),
}


def products():
    for language, region, currency in REGIONS:
        index = LANGUAGES.index(language)
        for category, items in CATALOG.items():
            for number, (emoji, euro_cents, names) in enumerate(items, 1):
                yield {
                    'id': f'{region.lower()}-{category}-{number}',
                    'language': language, 'region': region, 'category': category, 'emoji': emoji,
                    'name': names.split('|')[index], 'description': TEXT[language]['product'],
                    'source': 'reference', 'currency': currency,
                    'price': int((euro_cents * VALUE_SCALE[currency]).quantize(Decimal('1'), rounding=ROUND_HALF_UP)),
                }
