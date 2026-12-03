"""Original localized clues and national knowledge rounds."""


FILL_CLUES = (
    'Something in my beach bag: ___.|Zawartość mojej torby plażowej: ___.|In meiner Strandtasche: ___.|Dans mon sac de plage : ___.|Nella mia borsa da spiaggia: ___.|I min strandväska: ___.|En mi bolsa de playa: ___.',
    'Something I forgot before leaving home: ___.|Rzecz zostawiona w domu przez pomyłkę: ___.|Was ich vor dem Losgehen vergessen habe: ___.|Ce que j’ai oublié en partant : ___.|Quello che ho dimenticato uscendo: ___.|Något jag glömde innan jag gick hemifrån: ___.|Algo que olvidé al salir: ___.',
    'On a rainy day at home, I might ___.|Plan na deszczowy dzień w domu: ___.|An einem Regentag zu Hause könnte ich ___.|Par temps de pluie à la maison, je pourrais ___.|In casa, quando piove, potrei ___.|En regnig dag hemma kan jag ___.|En casa, cuando llueve, puedo ___.',
    'A topping on my pizza: ___.|Dodatek do mojej pizzy: ___.|Ein Belag auf meiner Pizza: ___.|Un ingrédient sur ma pizza : ___.|Un ingrediente sulla mia pizza: ___.|På min pizza: ___.|Un ingrediente de mi pizza: ___.',
    'Something that made a loud noise: ___.|Źródło głośnego dźwięku: ___.|Das laute Geräusch kam von: ___.|À l’origine du bruit : ___.|La causa del rumore: ___.|Något som lät högt: ___.|Algo que hizo mucho ruido: ___.',
    'Something growing in my garden: ___.|W moim ogrodzie rośnie: ___.|Etwas, das in meinem Garten wächst: ___.|Quelque chose qui pousse dans mon jardin : ___.|Qualcosa che cresce nel mio giardino: ___.|Något som växer i min trädgård: ___.|Algo que crece en mi huerto: ___.',
    'Something I saw at the train station: ___.|Na dworcu widać: ___.|Am Bahnhof sah ich: ___.|À la gare, j’ai vu : ___.|Alla stazione ho visto: ___.|På stationen såg jag: ___.|Algo que vi en la estación: ___.',
    'Something I use when painting: ___.|Narzędzie lub materiał do malowania: ___.|Etwas, das ich zum Malen brauche: ___.|Pour peindre, j’utilise : ___.|Qualcosa che uso per dipingere: ___.|Något jag använder när jag målar: ___.|Algo que uso al pintar: ___.',
    'A pet I might keep at home: ___.|Zwierzę domowe: ___.|Ein Haustier, das ich mir vorstellen kann: ___.|Un animal de compagnie que je pourrais avoir : ___.|Un animale da compagnia che potrei avere: ___.|Ett husdjur jag skulle kunna ha: ___.|Una mascota que podría tener: ___.',
    'Something I eat for breakfast: ___.|Na śniadanie może być: ___.|Bei mir zum Frühstück: ___.|À mon petit déjeuner : ___.|A colazione da me: ___.|Något jag äter till frukost: ___.|Algo que como en el desayuno: ___.',
    'Something in my school bag: ___.|Zawartość mojego plecaka szkolnego: ___.|In meiner Schultasche: ___.|Dans mon cartable : ___.|Nel mio zaino di scuola: ___.|I min skolväska: ___.|En mi mochila escolar: ___.',
    'Something I wear when it is cold: ___.|Coś do założenia na mróz: ___.|Etwas, das ich anziehe, wenn mir kalt ist: ___.|Un vêtement que je porte quand il fait froid : ___.|Qualcosa che indosso quando fa freddo: ___.|Något jag har på mig när det är kallt: ___.|Algo que me pongo cuando hace frío: ___.',
    'Something I see in the night sky: ___.|Na nocnym niebie widać: ___.|Etwas, das ich am Nachthimmel sehe: ___.|Dans le ciel de nuit, on aperçoit : ___.|Qualcosa che vedo nel cielo di notte: ___.|Något jag ser på natthimlen: ___.|Algo que veo en el cielo nocturno: ___.',
    'At the park, I might ___.|Pomysł na spędzenie czasu w parku: ___.|Im Park könnte ich ___.|Au parc, je pourrais : ___.|Al parco potrei ___.|I parken kan jag ___.|En el parque puedo ___.',
    'Something at my birthday party: ___.|Na urodzinach jest: ___.|Etwas auf meiner Geburtstagsfeier: ___.|À ma fête d’anniversaire : ___.|Qualcosa alla mia festa di compleanno: ___.|Något på mitt födelsedagskalas: ___.|Algo en mi fiesta de cumpleaños: ___.',
    'One thing I do before going on air: ___.|Jedna czynność przed rozpoczęciem transmisji: ___.|Was ich vor dem Livestream mache: ___.|Ce que je fais avant de lancer le direct : ___.|Una cosa che faccio prima della diretta: ___.|Något jag gör före sändning: ___.|Algo que hago antes de salir en directo: ___.',
)

# Authored answer boards with editable slot weights, not statistical surveys.
NATIONAL_BOARDS = {
    'pl': (
        ('Co można zjeść na polskim jarmarku?', 'Przekąska z polskiego jarmarku: ___.',
         'pierogi;oscypek;bigos;placki ziemniaczane;kiełbasa;pączek/pączki;chleb ze smalcem'),
        ('Jakie potrawy kojarzą się z tradycyjną polską Wigilią?', 'Potrawa z polskiego stołu wigilijnego: ___.',
         'barszcz/barszcz czerwony;pierogi z kapustą i grzybami;karp;kutia;makowiec;kompot z suszu;kapusta z grzybami'),
        ('Gdzie można się wybrać na wypoczynek w polskie góry?', 'Miejscowość na polski górski urlop: ___.',
         'Zakopane;Karpacz;Szklarska Poręba;Krynica-Zdrój;Wisła;Szczyrk;Szczawnica'),
    ),
    'de': (
        ('Was bekommt man auf dem Münchner Oktoberfest zu essen?', 'Etwas Essbares auf der Wiesn: ___.',
         'Brezel/Breze;Hendl;Bratwurst;Lebkuchenherz;Pommes;Zuckerwatte;Apfelstrudel'),
        ('Was könnte man auf einem deutschen Weihnachtsmarkt kaufen?', 'Etwas vom Weihnachtsmarkt: ___.',
         'Glühwein;gebrannte Mandeln;Lebkuchen;Christbaumschmuck;Kerzen;Maroni;Holzspielzeug'),
        ('Welche Urlaubsziele liegen an der deutschen Nordsee?', 'Ein Reiseziel an der deutschen Nordsee: ___.',
         'Sylt;Büsum;Cuxhaven;Norderney;Borkum;Sankt Peter-Ording;Helgoland'),
    ),
    'fr': (
        ('Que pourrait-on acheter dans une pâtisserie française ?', 'Dans la vitrine de la pâtisserie : ___.',
         'croissant;éclair;millefeuille/mille-feuille;chouquette;tarte aux fruits;Paris-Brest;flan pâtissier'),
        ('Que peut-on apercevoir en regardant passer le Tour de France ?', 'Au bord du Tour de France, je vois : ___.',
         'cyclistes/coureurs;maillot jaune;spectateurs;caravane;voitures d’équipe;motos;drapeaux'),
        ('Quelles villes peut-on visiter sur la Côte d’Azur ?', 'Une étape possible sur la Côte d’Azur : ___.',
         'Nice;Cannes;Antibes;Menton;Saint-Tropez;Fréjus;Villefranche-sur-Mer'),
    ),
    'it': (
        ('Cosa si può ordinare in una trattoria italiana?', 'Sul menù di una trattoria: ___.',
         'pasta;risotto;polpette;bruschetta;gnocchi;tiramisù/tiramisu;minestrone'),
        ('Cosa si può vedere al Carnevale di Venezia?', 'Durante il Carnevale, a Venezia si vede: ___.',
         'maschere;costumi;coriandoli;cappelli;piume;mantelli;gondole'),
        ('Cosa si può visitare passeggiando a Venezia?', 'Una tappa durante una visita a Venezia: ___.',
         'Piazza San Marco;Ponte di Rialto;Palazzo Ducale;Ponte dei Sospiri;Basilica di San Marco;Canal Grande;Gallerie dell’Accademia'),
    ),
    'sv': (
        ('Vad brukar man kunna bjuda på till svensk fika?', 'På fikabordet: ___.',
         'kaffe;kanelbulle;chokladboll;småkaka;saft;mjuk kaka;semla'),
        ('Vad kan man se på ett svenskt midsommarfirande?', 'Något på midsommarfirandet: ___.',
         'midsommarstång;blomsterkrans;sill;jordgubbstårta;nypotatis;dans;dragspel'),
        ('Vilka orter är möjliga mål för en resa till de svenska fjällen?', 'En möjlig destination i svenska fjällen: ___.',
         'Åre;Sälen;Idre;Funäsdalen;Hemavan;Abisko;Vemdalen'),
    ),
    'es': (
        ('¿Qué tapas se pueden pedir en un bar español?', 'Una tapa que pediría en un bar: ___.',
         'tortilla de patatas/tortilla española;croquetas;patatas bravas;aceitunas;jamón ibérico;gambas al ajillo;calamares'),
        ('¿Qué se suele ver en una cabalgata de Reyes en España?', 'En la cabalgata de Reyes veo: ___.',
         'Reyes Magos;carrozas;caramelos;pajes;coronas;músicos;luces'),
        ('¿Qué lugares se pueden visitar en la histórica ciudad de Sevilla?', 'Una parada en una visita por Sevilla: ___.',
         'Giralda;Real Alcázar/Alcázar;Plaza de España;Torre del Oro;Catedral de Sevilla;Parque de María Luisa;Triana'),
    ),
}

NATIONAL_REBUSES = {
    'pl': (
        ('🥖 🧈', 'bułka z masłem'),
        ('💬 🐺', 'o wilku mowa'),
        ('👩‍🍳 6️⃣ 🚫 🍽️', 'gdzie kucharek sześć tam nie ma co jeść'),
    ),
    'de': (
        ('🐈 🛍️ 💶', 'die Katze im Sack kaufen/Katze im Sack kaufen'),
        ('2️⃣ 🪰 👏', 'zwei Fliegen mit einer Klappe schlagen'),
        ('🦉 ➡️ 🏛️', 'Eulen nach Athen tragen'),
    ),
    'fr': (
        ('🌧️ 🪢', 'il pleut des cordes/pleuvoir des cordes'),
        ('👅 ➡️ 🐈', 'donner sa langue au chat'),
        ('🐈 🗣️ 😷', 'avoir un chat dans la gorge'),
    ),
    'it': (
        ('👄 🐺 🍀', 'in bocca al lupo'),
        ('👐 🕳️ 💸', 'avere le mani bucate/mani bucate'),
        ('🪰 ➡️ 🐘', 'fare di una mosca un elefante'),
    ),
    'sv': (
        ('🚫 🐄 🧊', 'ingen ko på isen'),
        ('🤏 🧂 🤨', 'ta det med en nypa salt/en nypa salt'),
        ('🦉 🌿 🌫️', 'ana ugglor i mossen/ugglor i mossen'),
    ),
    'es': (
        ('👤 ☁️ 💭', 'estar en las nubes'),
        ('🍞 😋', 'ser pan comido/pan comido'),
        ('🐴 🎁 🚫 🦷', 'a caballo regalado no le mires el diente/a caballo regalado no se le mira el diente'),
    ),
}


CULTURE = (
    ('Who painted the Mona Lisa?|Kto namalował Monę Lisę?|Wer malte die Mona Lisa?|Qui a peint La Joconde ?|Chi ha dipinto la Gioconda?|Vem målade Mona Lisa?|¿Quién pintó la Mona Lisa?', 'Leonardo da Vinci'),
    ('Who wrote Hamlet?|Kto napisał Hamleta?|Wer schrieb Hamlet?|Qui a écrit Hamlet ?|Chi ha scritto Amleto?|Vem skrev Hamlet?|¿Quién escribió Hamlet?', 'William Shakespeare'),
    ('Who wrote The Little Prince?|Kto napisał Małego Księcia?|Wer schrieb Der kleine Prinz?|Qui a écrit Le Petit Prince ?|Chi ha scritto Il piccolo principe?|Vem skrev Lille prinsen?|¿Quién escribió El principito?', 'Antoine de Saint-Exupéry'),
    ('Who composed the suite The Planets?|Kto skomponował suitę Planety?|Wer komponierte die Suite Die Planeten?|Qui a composé la suite Les Planètes ?|Chi ha composto la suite I pianeti?|Vem komponerade sviten Planeterna?|¿Quién compuso la suite Los planetas?', 'Gustav Holst'),
    ('Who wrote Don Quixote?|Kto napisał Don Kichota?|Wer schrieb Don Quijote?|Qui a écrit Don Quichotte ?|Chi ha scritto Don Chisciotte?|Vem skrev Don Quijote?|¿Quién escribió Don Quijote?', 'Miguel de Cervantes'),
    ('What is the name of the detective created by Arthur Conan Doyle?|Jak nazywa się detektyw stworzony przez Arthura Conan Doyle’a?|Wie heißt der von Arthur Conan Doyle erfundene Detektiv?|Quel détective Arthur Conan Doyle a-t-il créé ?|Come si chiama il detective creato da Arthur Conan Doyle?|Vad heter detektiven som skapades av Arthur Conan Doyle?|¿Cómo se llama el detective creado por Arthur Conan Doyle?', 'Sherlock Holmes'),
    ('Who painted Girl with a Pearl Earring?|Kto namalował Dziewczynę z perłą?|Wer malte Das Mädchen mit dem Perlenohrring?|Qui a peint La Jeune Fille à la perle ?|Chi ha dipinto La ragazza con l’orecchino di perla?|Vem målade Flicka med pärlörhänge?|¿Quién pintó La joven de la perla?', 'Johannes Vermeer/Jan Vermeer/Vermeer'),
    ('Who composed The Four Seasons?|Kto skomponował Cztery pory roku?|Wer komponierte Die vier Jahreszeiten?|Qui a composé Les Quatre Saisons ?|Chi ha composto Le quattro stagioni?|Vem komponerade De fyra årstiderna?|¿Quién compuso Las cuatro estaciones?', 'Antonio Vivaldi/Vivaldi'),
    ('Who wrote Frankenstein?|Kto napisał Frankensteina?|Wer schrieb Frankenstein?|Qui a écrit Frankenstein ?|Chi ha scritto Frankenstein?|Vem skrev Frankenstein?|¿Quién escribió Frankenstein?', 'Mary Shelley'),
    ('Who painted The Starry Night in 1889?|Kto namalował Gwiaździstą noc w 1889 roku?|Wer malte 1889 die Sternennacht?|Qui a peint La Nuit étoilée en 1889 ?|Chi ha dipinto Notte stellata nel 1889?|Vem målade Stjärnenatt 1889?|¿Quién pintó La noche estrellada en 1889?', 'Vincent van Gogh/Van Gogh'),
)


SPORT = (
    ('How many players does one team start with in an association football match?|Ilu zawodników jednej drużyny rozpoczyna mecz piłki nożnej?|Mit wie vielen Spielern beginnt eine Mannschaft ein Fußballspiel?|Avec combien de joueurs une équipe commence-t-elle un match de football ?|Con quanti giocatori inizia una squadra una partita di calcio?|Hur många spelare har ett lag när en fotbollsmatch börjar?|¿Cuántos jugadores tiene un equipo al comenzar un partido de fútbol?', '11'),
    ('How many rings appear in the Olympic symbol?|Ile kół ma symbol olimpijski?|Wie viele Ringe hat das olympische Symbol?|Combien d’anneaux compte le symbole olympique ?|Quanti anelli ha il simbolo olimpico?|Hur många ringar finns det i den olympiska symbolen?|¿Cuántos anillos tiene el símbolo olímpico?', '5'),
    ('In what sport would you perform a slam dunk?|W jakim sporcie wykonuje się wsad?|Bei welcher Sportart gibt es einen Dunking?|Dans quel sport réalise-t-on un dunk ?|In quale sport si esegue una schiacciata a canestro?|I vilken sport gör man en dunk?|¿En qué deporte se hace un mate a canasta?', 'basketball|koszykówka|Basketball|basket-ball|pallacanestro/basket|basket|baloncesto/básquetbol'),
    ('How many bases are there on a baseball diamond, including home plate?|Ile baz jest na boisku baseballowym, licząc bazę domową?|Wie viele Bases gibt es beim Baseball einschließlich der Home Plate?|Combien de bases y a-t-il au baseball, marbre compris ?|Quante basi ci sono nel baseball, compresa casa base?|Hur många baser finns det i baseboll om hemplattan räknas med?|¿Cuántas bases hay en el béisbol, incluido el plato de home?', '4'),
    ('In what sport is the Stanley Cup awarded?|W jakim sporcie przyznaje się Puchar Stanleya?|In welcher Sportart wird der Stanley Cup vergeben?|Dans quel sport décerne-t-on la Coupe Stanley ?|In quale sport viene assegnata la Stanley Cup?|I vilken sport delas Stanley Cup ut?|¿En qué deporte se entrega la Copa Stanley?', 'ice hockey/hockey|hokej na lodzie/hokej|Eishockey|hockey sur glace|hockey su ghiaccio|ishockey|hockey sobre hielo'),
    ('How many points is a successful basketball free throw worth?|Ile punktów daje celny rzut wolny w koszykówce?|Wie viele Punkte bringt ein erfolgreicher Freiwurf im Basketball?|Combien de points vaut un lancer franc réussi au basket ?|Quanto vale un tiro libero a segno nella pallacanestro?|Hur många poäng ger ett lyckat straffkast i basket?|¿Cuántos puntos vale un tiro libre anotado en baloncesto?', '1'),
    ('What country won the first men’s football World Cup in 1930?|Który kraj wygrał pierwsze męskie mistrzostwa świata w piłce nożnej w 1930 roku?|Welches Land gewann 1930 die erste Fußball-Weltmeisterschaft der Männer?|Quel pays a remporté la première Coupe du monde masculine de football en 1930 ?|Quale paese vinse il primo mondiale maschile di calcio nel 1930?|Vilket land vann det första fotbolls-VM för herrar 1930?|¿Qué país ganó el primer Mundial masculino de fútbol en 1930?', 'Uruguay|Urugwaj|Uruguay|Uruguay|Uruguay|Uruguay|Uruguay'),
    ('In which country were the 1998 Winter Olympics in Nagano hosted?|W którym kraju odbyły się Zimowe Igrzyska Olimpijskie w Nagano w 1998 roku?|In welchem Land fanden die Olympischen Winterspiele 1998 in Nagano statt?|Dans quel pays se sont tenus les Jeux olympiques d’hiver de Nagano en 1998 ?|In quale paese si disputarono le Olimpiadi invernali di Nagano 1998?|I vilket land hölls vinter-OS i Nagano 1998?|¿En qué país se celebraron los Juegos Olímpicos de Invierno de Nagano de 1998?', 'Japan|Japonia|Japan|Japon|Giappone|Japan|Japón'),
    ('What colour is worn by the Tour de France overall leader?|Jaki kolor ma koszulka lidera Tour de France?|Welche Farbe hat das Trikot des Gesamtführenden der Tour de France?|Quelle couleur porte le leader du classement général du Tour de France ?|Di che colore è la maglia del leader del Tour de France?|Vilken färg bär totalledaren i Tour de France?|¿De qué color es el maillot del líder del Tour de Francia?', 'yellow|żółty/żółta|gelb|jaune|giallo/gialla|gul|amarillo/amarilla'),
    ('What is the number of holes in a standard full round of golf?|Ile dołków ma standardowa pełna runda golfa?|Wie viele Löcher hat eine volle reguläre Golfrunde?|Combien de trous compte un parcours de golf standard complet ?|Quante buche ha un giro completo standard di golf?|Hur många hål ingår i en standardrunda golf?|¿Cuántos hoyos tiene una vuelta de golf estándar completa?', '18'),
)


NATURE = (
    ('How many legs has an adult spider?|Ile nóg ma dorosły pająk?|Wie viele Beine hat eine erwachsene Spinne?|Combien de pattes a une araignée adulte ?|Quante zampe ha un ragno adulto?|Hur många ben har en vuxen spindel?|¿Cuántas patas tiene una araña adulta?', '8'),
    ('Which is the largest of the living cat species by mass?|Który z żyjących gatunków kotowatych jest najcięższy?|Welche lebende Katzenart ist am schwersten?|Quel félin vivant est le plus lourd ?|Quale specie di felino vivente è la più pesante?|Vilket nu levande kattdjur väger mest?|¿Qué especie viva de felino pesa más?', 'tiger|tygrys|Tiger|tigre|tigre|tiger|tigre'),
    ('What is the tallest land animal?|Jakie jest najwyższe zwierzę lądowe?|Welches ist das größte Landtier nach Höhe?|Quel est l’animal terrestre le plus haut ?|Qual è l’animale terrestre più alto?|Vilket är det högsta landdjuret?|¿Cuál es el animal terrestre más alto?', 'giraffe|żyrafa|Giraffe|girafe|giraffa|giraff|jirafa'),
    ('What is the largest animal known to exist today?|Jakie jest największe obecnie żyjące zwierzę?|Welches heute lebende Tier ist das größte?|Quel est le plus grand animal vivant actuellement connu ?|Qual è il più grande animale vivente conosciuto?|Vilket är det största djuret som finns i dag?|¿Cuál es el animal vivo más grande que se conoce?', 'blue whale|płetwal błękitny|Blauwal|baleine bleue|balenottera azzurra|blåval|ballena azul'),
    ('How many hearts does an octopus have?|Ile serc ma ośmiornica?|Wie viele Herzen hat ein Oktopus?|Combien de cœurs possède un poulpe ?|Quanti cuori ha un polpo?|Hur många hjärtan har en bläckfisk av typen åttaarmad bläckfisk?|¿Cuántos corazones tiene un pulpo?', '3'),
    ('Which flightless Australian bird appears on the national coat of arms next to a kangaroo?|Jaki nielot znajduje się obok kangura w herbie Australii?|Welcher flugunfähige Vogel steht im australischen Wappen neben dem Känguru?|Quel oiseau terrestre figure aux côtés du kangourou sur les armoiries australiennes ?|Quale uccello incapace di volare compare nello stemma australiano accanto al canguro?|Vilken flygoförmögen fågel står bredvid kängurun i Australiens riksvapen?|¿Qué ave no voladora aparece junto al canguro en el escudo de Australia?', 'emu|emu|Emu|émeu|emù|emu|emú'),
    ('Which mammal has a duck-like bill and lays eggs?|Który ssak ma dziób podobny do kaczego i składa jaja?|Welches Säugetier hat einen entenartigen Schnabel und legt Eier?|Quel mammifère possède un bec semblable à celui d’un canard et pond des œufs ?|Quale mammifero ha il becco simile a quello di un’anatra e depone uova?|Vilket däggdjur har ankliknande näbb och lägger ägg?|¿Qué mamífero tiene un pico parecido al de un pato y pone huevos?', 'platypus|dziobak|Schnabeltier|ornithorynque|ornitorinco|näbbdjur|ornitorrinco'),
    ('Which animal has a mane and is often called the king of the beasts?|Jakie zwierzę z grzywą nazywa się królem zwierząt?|Welches Tier mit Mähne wird oft König der Tiere genannt?|Quel animal à crinière appelle-t-on souvent le roi des animaux ?|Quale animale con la criniera è chiamato il re degli animali?|Vilket djur med man brukar kallas djurens konung?|¿Qué animal con melena se conoce como el rey de los animales?', 'lion|lew|Löwe|lion|leone|lejon|león'),
    ('What bee product is made mainly from nectar?|Jaki produkt pszczeli powstaje głównie z nektaru?|Welches Bienenprodukt wird hauptsächlich aus Nektar hergestellt?|Quel produit des abeilles est élaboré principalement à partir de nectar ?|Quale prodotto delle api è fatto principalmente con il nettare?|Vilken biprodukt görs huvudsakligen av nektar?|¿Qué producto de las abejas se elabora principalmente con néctar?', 'honey|miód|Honig|miel|miele|honung|miel'),
    ('What name is given to the stage of a butterfly’s life between caterpillar and adult?|Jak nazywa się stadium motyla między gąsienicą a postacią dorosłą?|Wie heißt das Stadium zwischen Raupe und ausgewachsenem Schmetterling?|Comment s’appelle le stade d’un papillon entre la chenille et l’adulte ?|Come si chiama lo stadio della farfalla tra bruco e adulto?|Vad kallas fjärilens stadium mellan larv och vuxen?|¿Cómo se llama la etapa de la mariposa entre la oruga y el adulto?', 'pupa/chrysalis|poczwarka|Puppe|chrysalide|crisalide|puppa|crisálida/pupa'),
)


# The national pack uses question | correct answer / alias | optional distractors.
NATIONAL = {
    'en': (
        'Which Scottish city is the capital of Scotland?|Edinburgh|Glasgow|Aberdeen|Dundee',
        'Which English city is known for the Roman baths built around natural hot springs?|Bath|York|Leeds|Cambridge',
        'Which river runs through London?|Thames/River Thames|Severn|Tyne|Trent',
        'Which UK author wrote Pride and Prejudice?|Jane Austen|Mary Shelley|Virginia Woolf|George Eliot',
        'Which Welsh city is the capital of Wales?|Cardiff|Swansea|Newport|Bangor',
        'Which flower is traditionally associated with England in the emblem of the Tudor dynasty?|rose/Tudor rose|daffodil|thistle|shamrock',
        'What is the name of the prehistorical stone circle on Salisbury Plain?|Stonehenge',
        'Which composer wrote Pomp and Circumstance March No. 1?|Edward Elgar/Elgar',
        'Which English city is associated with the Beatles?|Liverpool',
    ),
    'pl': (
        'W którym mieście urodził się Mikołaj Kopernik?|Toruń|Gdańsk|Kraków|Lublin',
        'Która rzeka przepływa przez Warszawę?|Wisła|Odra|Warta|San',
        'W którym roku Polska wstąpiła do Unii Europejskiej?|2004|1999|2007|2010',
        'Kto napisał Pana Tadeusza?|Adam Mickiewicz/Mickiewicz|Juliusz Słowacki|Aleksander Fredro|Henryk Sienkiewicz',
        'Który szczyt jest najwyższym punktem na terytorium Polski?|Rysy|Giewont|Śnieżka|Babia Góra',
        'Jak nazywa się krakowska melodia grana z wieży kościoła Mariackiego?|hejnał mariacki|mazurek|polonez|oberek',
        'Jakie nadmorskie miasto jest częścią Trójmiasta obok Gdańska i Sopotu?|Gdynia',
        'Który polski kompozytor urodził się w Żelazowej Woli?|Fryderyk Chopin/Chopin',
        'Jak nazywa się najstarsza część Krakowa, otoczona dawniej murami miejskimi?|Stare Miasto',
        'Co po polsku oznacza zwrot „bułka z masłem” użyty w przenośni?|coś łatwego/łatwe zadanie/prosta sprawa',
        'Z siatkówki słynie hala sportowa Spodek. W jakim mieście się znajduje?|Katowice',
    ),
    'de': (
        'In welcher deutschen Stadt steht das Brandenburger Tor?|Berlin|Bonn|Hamburg|Dresden',
        'In welchem Jahr wurde die Deutsche Einheit vollzogen?|1990|1989|1992|1949',
        'In welchem Bundesland liegt München?|Bayern|Hessen|Sachsen|Thüringen',
        'Wer komponierte die Oper Die Zauberflöte?|Wolfgang Amadeus Mozart/Mozart|Johann Sebastian Bach|Richard Wagner|Ludwig van Beethoven',
        'Welcher Fluss fließt durch Köln?|Rhein|Elbe|Donau|Main',
        'Wie heißt das Münchner Volksfest auf der Theresienwiese?|Oktoberfest/Wiesn|Cannstatter Wasen|Karneval|Kieler Woche',
        'In welcher Stadt wurde Ludwig van Beethoven geboren?|Bonn',
        'Welche Stadt ist für ihre Buchmesse und die historische Paulskirche bekannt?|Frankfurt am Main/Frankfurt',
        'Welche Brüder veröffentlichten die Kinder- und Hausmärchen?|Brüder Grimm/Jacob und Wilhelm Grimm/Grimm',
        'Wie nennt man die große Kirche neben dem Hauptbahnhof in Köln?|Kölner Dom/Dom',
        'Wie heißt der Fußballverein, der seine Heimspiele im Signal Iduna Park austrägt?|Borussia Dortmund/BVB',
    ),
    'fr': (
        'Dans quelle ville se trouve la basilique Notre-Dame de la Garde ?|Marseille|Lyon|Nice|Bordeaux',
        'En quelle année a eu lieu la prise de la Bastille ?|1789|1776|1815|1799',
        'Quel fleuve traverse Paris ?|Seine|Loire|Rhône|Garonne',
        'Qui a écrit Les Misérables ?|Victor Hugo|Émile Zola|Honoré de Balzac|Alexandre Dumas',
        'Dans quelle région se trouve le Mont-Saint-Michel ?|Normandie|Bretagne|Île-de-France|Alsace',
        'Quelle course cycliste se termine traditionnellement à Paris ?|Tour de France|Tour d’Italie|Tour d’Espagne|Paris-Roubaix',
        'Quel musée parisien abrite La Joconde ?|Louvre/musée du Louvre',
        'Dans quelle ville se tient le festival international du film dont le prix est la Palme d’or ?|Cannes',
        'Quel Français a écrit Le Tour du monde en quatre-vingts jours ?|Jules Verne',
        'Quelle ville d’Alsace abrite le siège du Parlement européen ?|Strasbourg',
        'Que signifie « donner sa langue au chat » devant une énigme ?|renoncer à trouver/abandonner/ne pas trouver la réponse',
    ),
    'it': (
        'In quale città italiana si trova il Colosseo?|Roma|Milano|Napoli|Torino',
        'Chi scrisse la Divina Commedia?|Dante Alighieri/Dante|Francesco Petrarca|Giovanni Boccaccio|Ludovico Ariosto',
        'Quale fiume attraversa Firenze?|Arno|Po|Tevere|Adige',
        'Quale vulcano domina il golfo di Napoli?|Vesuvio|Etna|Stromboli|Vulcano',
        'In quale città si tiene il festival della canzone italiana al Teatro Ariston?|Sanremo|Genova|Bologna|Bari',
        'Quale squadra milanese è tradizionalmente chiamata «i rossoneri»?|Milan/AC Milan|Inter|Juventus|Roma',
        'Quale città è famosa per Piazza San Marco e per le gondole?|Venezia',
        'Quale compositore nato a Busseto scrisse Aida?|Giuseppe Verdi/Verdi',
        'Quale artista dipinse il soffitto della Cappella Sistina?|Michelangelo/Michelangelo Buonarroti',
        'Quale lingua si intende con «la lingua del sì» in riferimento a Dante?|italiano',
        'In quale città della Toscana si trova la celebre torre pendente?|Pisa',
    ),
    'sv': (
        'I vilken stad hålls Nobelfesten varje år?|Stockholm|Göteborg|Uppsala|Malmö',
        'Vem skrev böckerna om Pippi Långstrump?|Astrid Lindgren|Selma Lagerlöf|August Strindberg|Tove Jansson',
        'Vilket svenskt landskap förknippas med dalahästen?|Dalarna|Skåne|Småland|Jämtland',
        'Vilken älv rinner ut vid Göteborg?|Göta älv|Dalälven|Ume älv|Torne älv',
        'Vilken grupp vann Eurovision 1974 med Waterloo?|ABBA|Roxette|Europe|Ace of Base',
        'Vilken svensk stad är känd för sitt universitet grundat 1477?|Uppsala|Lund|Växjö|Karlstad',
        'Vad heter skidloppet som går från Sälen till Mora?|Vasaloppet',
        'Vem skrev Nils Holgerssons underbara resa genom Sverige?|Selma Lagerlöf',
        'Vad heter bron som förbinder Malmö och Köpenhamn?|Öresundsbron',
        'Vilken ort är känd för det årliga ishotellet i Lappland?|Jukkasjärvi',
        'Vad betyder uttrycket ”ingen ko på isen”?|ingen fara/inget problem',
    ),
    'es': (
        '¿En qué ciudad se encuentra la Sagrada Familia?|Barcelona|Madrid|Valencia|Sevilla',
        '¿Quién escribió Don Quijote de la Mancha?|Miguel de Cervantes/Cervantes|Lope de Vega|Calderón de la Barca|Francisco de Quevedo',
        '¿En qué ciudad se encuentra la Alhambra?|Granada|Córdoba|Toledo|Segovia',
        '¿Cuál es el río que atraviesa Zaragoza?|Ebro|Tajo|Duero|Guadalquivir',
        '¿Quién pintó Las meninas?|Diego Velázquez/Velázquez|Francisco de Goya|Pablo Picasso|Salvador Dalí',
        '¿En qué ciudad se celebra la fiesta de San Fermín con sus encierros?|Pamplona|Bilbao|Burgos|Logroño',
        '¿En qué ciudad se celebra tradicionalmente la Tomatina?|Buñol',
        '¿Qué ciudad se asocia con el Museo Guggenheim diseñado por Frank Gehry?|Bilbao',
        '¿Cómo se llama el campo del Real Madrid, inaugurado en 1947 y rebautizado en 1955?|Santiago Bernabéu/Bernabéu',
        '¿Qué archipiélago español alberga el Teide?|Canarias/islas Canarias',
        '¿Qué significa «tirar la toalla» en sentido figurado?|rendirse/abandonar/dejar de intentarlo',
    ),
}
