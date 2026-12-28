# Texte vérifié au 28/12/2026. Chaque entrée : (phrase affichée, plans visuels).
# Un plan = (type, titre, sous-titre). Types : big, date, map, timeline, doc, stat, stamp.
S = []
def s(text, *shots): S.append((text, list(shots)))

s("24 décembre 2026. À Marrakech, le rappeur Maes est de nouveau interpellé.",
  ("date","24 DÉC. 2026","Marrakech"), ("map","MARRAKECH","interpellation"), ("big","MAES","de nouveau interpellé"))
s("Un mois à peine après sa sortie de prison.", ("stat","1 MOIS","depuis sa libération"), ("big","LIBRE ?","pas pour longtemps"))
s("La justice française le soupçonne d'avoir commandité trois attaques.",
  ("doc","MANDAT D'ARRÊT","émis par la France"), ("stat","3","attaques visées par l'enquête"))
s("Il n'a pas été jugé pour ces faits : il est présumé innocent.",
  ("stamp","PRÉSUMÉ INNOCENT","article 9-1 du Code civil"), ("big","NON JUGÉ","à ce jour"))
s("Voici son dossier.", ("big","RAP DÉCLASSIFIÉ","le dossier Maes"))
s("Walid Georgey, dit Maes, est né le 10 janvier 1995 à Villepinte.",
  ("doc","WALID GEORGEY","nom de scène : Maes"), ("date","10 JANV. 1995","Villepinte, Seine-Saint-Denis"), ("map","VILLEPINTE","naissance"))
s("Il grandit à Sevran, dans le quartier des Beaudottes, et commence le rap à quatorze ans.",
  ("map","SEVRAN","les Beaudottes"), ("big","LES BEAUDOTTES","Sevran"), ("stat","14 ANS","les premiers textes"))
s("En 2018, son premier album, Pure, l'installe parmi les rappeurs qui comptent.",
  ("date","2018","premier album"), ("big","PURE","certifié multi-platine"), ("timeline","2018","Pure"))
s("Deux ans plus tard, Les Derniers Salopards devient disque de diamant.",
  ("date","2020","deuxième album"), ("big","LES DERNIERS SALOPARDS","2020"), ("stat","DIAMANT","certification SNEP"))
s("Suivront Omerta en 2023, puis La vie continue en 2024.",
  ("big","OMERTA","2023"), ("big","LA VIE CONTINUE","2024"), ("timeline","2024","La vie continue"))
s("Depuis 2022, le rappeur réside à Dubaï.", ("map","DUBAÏ","résidence depuis 2022"), ("date","2022","départ de France"))
s("En juin 2024, le tribunal correctionnel de Paris le juge en son absence.",
  ("date","JUIN 2024","tribunal de Paris"), ("doc","JUGEMENT","rendu en son absence"))
s("Il est condamné à dix mois de prison et dix mille euros d'amende pour des violences en réunion commises en 2018.",
  ("stat","10 MOIS","de prison"), ("stat","10 000 €","d'amende"), ("doc","VIOLENCES EN RÉUNION","faits de 2018"), ("timeline","2018","les faits"))
s("En janvier 2025, il est arrêté à son arrivée à l'aéroport de Casablanca.",
  ("date","JANV. 2025","arrestation"), ("map","CASABLANCA","aéroport"), ("big","ARRÊTÉ","à sa descente d'avion"))
s("La justice marocaine le poursuit dans une affaire de tentative d'enlèvement et de séquestration.",
  ("doc","PROCÉDURE MAROCAINE","tentative d'enlèvement"), ("big","SÉQUESTRATION","les faits reprochés"))
s("En novembre 2025, en première instance, il est condamné à sept ans de prison.",
  ("date","NOV. 2025","première instance"), ("stat","7 ANS","de prison"), ("timeline","2025","7 ans"))
s("Mais en novembre 2026, la cour d'appel de Tanger change la donne.",
  ("map","TANGER","cour d'appel"), ("date","NOV. 2026","le procès en appel"))
s("Elle écarte la bande criminelle et ramène la peine à un an.",
  ("stamp","BANDE CRIMINELLE ÉCARTÉE","arrêt d'appel"), ("stat","1 AN","au lieu de 7"))
s("Après près de deux ans de détention, la peine est déjà purgée : Maes sort de prison.",
  ("stat","22 MOIS","de détention"), ("big","LIBÉRÉ","novembre 2026"), ("timeline","2026","libération"))
s("La liberté sera courte.", ("big","RÉPIT","de courte durée"))
s("Le mandat français porte sur une enquête de la juridiction interrégionale spécialisée de Paris.",
  ("doc","JIRS DE PARIS","criminalité organisée"), ("big","L'ENQUÊTE","française"))
s("Elle vise une attaque à Villepinte en octobre 2023.",
  ("map","VILLEPINTE","octobre 2023"), ("date","OCT. 2023","première attaque visée"))
s("Puis deux autres, à Sevran et à Aulnay-sous-Bois, entre mai et juin 2024.",
  ("map","SEVRAN","mai - juin 2024"), ("map","AULNAY","mai - juin 2024"), ("date","MAI - JUIN 2024","deux attaques"))
s("Deux personnes ont été tuées et plusieurs autres blessées.", ("stat","2","morts"), ("big","PLUSIEURS BLESSÉS","Seine-Saint-Denis"))
s("Sur fond, selon les enquêteurs, de rivalités entre bandes.", ("big","RIVALITÉS","selon les enquêteurs"))
s("Reste une question : la France pourra-t-elle le juger ?", ("big","ET MAINTENANT ?","la question"), ("map","PARIS","le juger ?"))
s("Maes possède la double nationalité, française et marocaine.",
  ("doc","DOUBLE NATIONALITÉ","France et Maroc"), ("big","FRANÇAIS ET MAROCAIN","deux passeports"))
s("Or le Maroc n'extrade pas ses nationaux : son transfert vers la France paraît très incertain.",
  ("stamp","EXTRADITION INCERTAINE","nationalité marocaine"), ("map","MARRAKECH","vers la France ?"), ("big","INCERTAIN","le transfert"))
s("Des disques de diamant aux tribunaux, le dossier reste ouvert.",
  ("stat","DIAMANT","la musique"), ("doc","DOSSIER OUVERT","affaire en cours"))
s("Jusqu'à un jugement, pour les faits non jugés, la présomption d'innocence s'impose.",
  ("stamp","PRÉSOMPTION D'INNOCENCE","faits non jugés"), ("big","À SUIVRE","Rap Déclassifié"))

SOURCES = "Sources : Le Monde et AFP (via Ouest-France, CNews, Yabiladi), Médias24, Generations, Deezer. Voix : Piper « siwis » (données CC BY 4.0). Musique originale."
