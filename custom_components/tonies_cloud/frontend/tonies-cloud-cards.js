/*! Tonies Cloud Cards | MIT | part of https://github.com/M-Rapske/ha-tonies-cloud */
const VERSION = "0.3.1";
const DOMAIN = "tonies_cloud";
const HOUR = 3600e3, DAY = 24 * HOUR;
const ACCEPT = "audio/*,.mp3,.m4a,.m4b,.aac,.ogg,.oga,.opus,.flac,.wav,.wma,.aif,.aiff";

const ICON = {
  back: "M20 11H7.83l5.59-5.59L12 4l-8 8l8 8l1.41-1.41L7.83 13H20z",
  chevron: "M8.59 16.58L13.17 12L8.59 7.41L10 6l6 6l-6 6z",
  up: "M7.41 15.41L12 10.83l4.59 4.58L18 14l-6-6l-6 6z",
  down: "M7.41 8.59L12 13.17l4.59-4.58L18 10l-6 6l-6-6z",
  check: "M9 16.17L4.83 12l-1.42 1.41L9 19L21 7l-1.41-1.41z",
  box: "M17 2H7a3 3 0 0 0-3 3v14a3 3 0 0 0 3 3h10a3 3 0 0 0 3-3V5a3 3 0 0 0-3-3m-5 3a2 2 0 1 1 0 4a2 2 0 0 1 0-4m0 14a4.5 4.5 0 1 1 0-9a4.5 4.5 0 0 1 0 9m0-7a2.5 2.5 0 1 0 0 5a2.5 2.5 0 0 0 0-5",
  figure: "M12 2a4.5 4.5 0 1 0 0 9a4.5 4.5 0 0 0 0-9M6 21h12v-3a6 6 0 0 0-12 0z",
  volume: "M14 3.23v2.06a7 7 0 0 1 0 13.42v2.06a9 9 0 0 0 0-17.54M16.5 12A4.5 4.5 0 0 0 14 7.97v8.05A4.5 4.5 0 0 0 16.5 12M3 9v6h4l5 5V4L7 9z",
  phones: "M12 1a9 9 0 0 0-9 9v7a3 3 0 0 0 3 3h3v-8H5v-2a7 7 0 0 1 14 0v2h-4v8h3a3 3 0 0 0 3-3v-7a9 9 0 0 0-9-9",
  light: "M12 7a5 5 0 1 0 0 10a5 5 0 0 0 0-10m-1-6h2v4h-2zm0 18h2v4h-2zM1 11h4v2H1zm18 0h4v2h-4zM4.2 5.6l1.4-1.4l2.9 2.8l-1.5 1.4zm11.3 11.3l1.4-1.4l2.9 2.8l-1.4 1.5zm0-9.9l2.9-2.8l1.4 1.4l-2.9 2.8zM4.2 18.4L7 15.5l1.5 1.4l-2.9 2.9z",
  moon: "M14 2c1.82 0 3.53.5 5 1.35c-2.99 1.73-5 4.95-5 8.65s2.01 6.92 5 8.65A10 10 0 0 1 14 22C8.48 22 4 17.52 4 12S8.48 2 14 2",
  sync: "M12 18a6 6 0 0 1-6-6c0-1 .25-1.97.7-2.8L5.24 7.74A8 8 0 0 0 12 20v3l4-4l-4-4m0-11V1L8 5l4 4V6a6 6 0 0 1 6 6c0 1-.25 1.97-.7 2.8l1.46 1.46A8 8 0 0 0 12 4",
  alert: "M13 14h-2V9h2m0 9h-2v-2h2M1 21h22L12 2z",
  info: "M13 9h-2V7h2m0 10h-2v-6h2m-1-9a10 10 0 1 0 0 20a10 10 0 0 0 0-20",
  mail: "M20 8l-8 5l-8-5V6l8 5l8-5m0-2H4a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2V6a2 2 0 0 0-2-2",
  mic: "M12 2a3 3 0 0 1 3 3v6a3 3 0 0 1-6 0V5a3 3 0 0 1 3-3m7 9a7 7 0 0 1-6 6.92V21h-2v-3.08A7 7 0 0 1 5 11h2a5 5 0 0 0 10 0z",
  upload: "M9 16v-6H5l7-7l7 7h-4v6zm-4 4v-2h14v2z",
  stop: "M18 18H6V6h12z",
  trash: "M19 4h-3.5l-1-1h-5l-1 1H5v2h14M6 19a2 2 0 0 0 2 2h8a2 2 0 0 0 2-2V7H6z",
  undo: "M12.5 8c-2.65 0-5.05 1-6.9 2.6L2 7v9h9l-3.62-3.62A8 8 0 0 1 12.5 10c3.54 0 6.55 2.31 7.6 5.5l2.37-.78A10.5 10.5 0 0 0 12.5 8",
  lock: "M12 17a2 2 0 0 0 2-2a2 2 0 1 0-2 2m6-9a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V10a2 2 0 0 1 2-2h1V6a5 5 0 0 1 10 0v2zm-6-5a3 3 0 0 0-3 3v2h6V6a3 3 0 0 0-3-3",
  play: "M8 5.14v14l11-7z",
  pause: "M14 19h4V5h-4M6 19h4V5H6z",
  prev: "M6 18V6h2v12zm3.5-6L18 6v12z",
  next: "M16 18h2V6h-2M6 18l8.5-6L6 6z",
  battery: "M16.67 4H15V2H9v2H7.33A1.33 1.33 0 0 0 6 5.33v15.34C6 21.4 6.6 22 7.33 22h9.34A1.33 1.33 0 0 0 18 20.67V5.33C18 4.6 17.4 4 16.67 4",
  dice: "M5 3h14a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2m2 2a2 2 0 1 0 0 4a2 2 0 0 0 0-4m10 10a2 2 0 1 0 0 4a2 2 0 0 0 0-4m-5-5a2 2 0 1 0 0 4a2 2 0 0 0 0-4",
};

const LANGS = ["de", "en", "nl", "fr", "it", "es", "pl"];
/* German is the original. Order: de, en, nl, fr, it, es, pl */
const TEXT = {
  overview: ["Übersicht", "Overview", "Overzicht", "Aperçu", "Panoramica", "Resumen", "Przegląd"],
  collection: ["Sammlung", "Collection", "Verzameling", "Collection", "Collezione", "Colección", "Kolekcja"],
  analysis: ["Analyse", "Analysis", "Analyse", "Analyse", "Analisi", "Análisis", "Analiza"],
  view: ["Ansicht", "View", "Weergave", "Vue", "Vista", "Vista", "Widok"],
  loading: ["Daten werden geladen", "Loading data", "Gegevens laden", "Chargement", "Caricamento", "Cargando datos", "Wczytywanie danych"],
  missing: ["Integration nicht gefunden", "Integration not found", "Integratie niet gevonden", "Intégration introuvable", "Integrazione non trovata", "Integración no encontrada", "Nie znaleziono integracji"],
  missingText: ["Richte zuerst die Integration Tonies Cloud ein.", "Set up the Tonies Cloud integration first.", "Stel eerst de integratie Tonies Cloud in.", "Configurez d'abord l'intégration Tonies Cloud.", "Configura prima l'integrazione Tonies Cloud.", "Configura primero la integración Tonies Cloud.", "Najpierw skonfiguruj integrację Tonies Cloud."],
  notLoaded: ["Tonies Cloud ist gerade nicht verbunden", "Tonies Cloud is not connected right now", "Tonies Cloud is nu niet verbonden", "Tonies Cloud n'est pas connecté", "Tonies Cloud non è connesso", "Tonies Cloud no está conectado", "Tonies Cloud nie jest połączony"],
  notLoadedText: ["Details stehen unter Einstellungen, Geräte & Dienste.", "See Settings, Devices & services for details.", "Zie Instellingen, Apparaten & diensten.", "Voir Paramètres, Appareils et services.", "Vedi Impostazioni, Dispositivi e servizi.", "Consulta Ajustes, Dispositivos y servicios.", "Szczegóły: Ustawienia, Urządzenia oraz usługi."],
  gone: ["Nicht gefunden", "Not found", "Niet gevonden", "Introuvable", "Non trovato", "No encontrado", "Nie znaleziono"],
  goneText: ["Wähle im Editor der Karte ein anderes Gerät.", "Choose another device in the card editor.", "Kies een ander apparaat in de kaarteditor.", "Choisissez un autre appareil dans l'éditeur.", "Scegli un altro dispositivo nell'editor.", "Elige otro dispositivo en el editor.", "Wybierz inne urządzenie w edytorze karty."],
  awake: ["Wach", "Awake", "Wakker", "Éveillée", "Attiva", "Activa", "Aktywny"],
  asleep: ["Schläft", "Asleep", "Slaapt", "En veille", "In standby", "En reposo", "Uśpiony"],
  lastAwake: ["zuletzt wach {0}", "last awake {0}", "laatst wakker {0}", "dernier éveil {0}", "ultima attività {0}", "última actividad {0}", "ostatnio aktywny {0}"],
  todayFor: ["heute {0}", "{0} today", "vandaag {0}", "{0} aujourd'hui", "oggi {0}", "hoy {0}", "dzisiaj {0}"],
  noTracker: ["Wachzeit unbekannt", "Time awake unknown", "Tijd wakker onbekend", "Temps d'éveil inconnu", "Tempo di attività sconosciuto", "Tiempo de actividad desconocido", "Czas aktywności nieznany"],
  volume: ["Lautstärke, höchstens", "Volume, at most", "Volume, hoogstens", "Volume, au plus", "Volume, al massimo", "Volumen, como máximo", "Głośność, najwyżej"],
  phones: ["Kopfhörer, höchstens", "Headphones, at most", "Koptelefoon, hoogstens", "Casque, au plus", "Cuffie, al massimo", "Auriculares, como máximo", "Słuchawki, najwyżej"],
  led: ["LED", "LED", "Led", "LED", "LED", "LED", "LED"],
  on: ["An", "On", "Aan", "Oui", "Accesa", "Encendida", "Wł."],
  dimmed: ["Gedimmt", "Dimmed", "Gedimd", "Tamisée", "Attenuata", "Atenuada", "Przyciem."],
  off: ["Aus", "Off", "Uit", "Non", "Spenta", "Apagada", "Wył."],
  unchanged: ["Nicht ändern", "Do not change", "Niet wijzigen", "Ne pas modifier", "Non modificare", "No cambiar", "Nie zmieniaj"],
  tap: ["Klapsen und Kippen", "Tap and tilt", "Tikken en kantelen", "Taper et incliner", "Colpi e inclinazione", "Tocar e inclinar", "Klepanie i przechylanie"],
  tapSub: ["Kapitel wechseln und spulen", "Change chapters and wind", "Hoofdstuk wisselen en spoelen", "Changer de chapitre et avancer", "Cambia capitolo e scorri", "Cambiar de capítulo y avanzar", "Zmiana rozdziału i przewijanie"],
  tapDir: ["Nächstes Kapitel", "Next chapter", "Volgend hoofdstuk", "Chapitre suivant", "Capitolo successivo", "Siguiente capítulo", "Następny rozdział"],
  left: ["Klaps links", "Tap left", "Tik links", "Tape à gauche", "Colpo a sinistra", "Toque izquierdo", "Klepnij z lewej"],
  right: ["Klaps rechts", "Tap right", "Tik rechts", "Tape à droite", "Colpo a destra", "Toque derecho", "Klepnij z prawej"],
  night: ["Nachtruhe", "Night mode", "Nachtstand", "Mode nuit", "Modalità notte", "Modo noche", "Tryb nocny"],
  nightOn: ["{0} bis {1}: {2} %", "{0} to {1}: {2} %", "{0} tot {1}: {2} %", "{0} à {1} : {2} %", "{0} – {1}: {2} %", "{0} a {1}: {2} %", "{0} do {1}: {2} %"],
  nightOff: ["Nachts automatisch leiser", "Quieter at night, automatically", "'s Nachts automatisch zachter", "Moins fort la nuit", "Più basso di notte", "Más bajo por la noche", "W nocy automatycznie ciszej"],
  earHint: ["Drücke nach {0} und nach {1} ein Ohr etwa 3 Sekunden, bis ein Ton kommt. Erst dann übernimmt die Box die neue Lautstärke.", "After {0} and after {1}, hold one ear for about 3 seconds until you hear a sound. Only then does the box take over the new volume.", "Houd na {0} en na {1} een oor ongeveer 3 seconden ingedrukt tot je een toon hoort. Pas dan neemt de box het nieuwe volume over.", "Après {0} et après {1}, appuyez environ 3 secondes sur une oreille jusqu'au son. La boîte n'applique le nouveau volume qu'à ce moment.", "Dopo le {0} e dopo le {1}, tieni premuto un orecchio per circa 3 secondi fino al suono. Solo allora la box adotta il nuovo volume.", "Después de las {0} y de las {1}, mantén pulsada una oreja unos 3 segundos hasta oír un sonido. Solo entonces la caja aplica el nuevo volumen.", "Po {0} i po {1} przytrzymaj ucho około 3 sekundy, aż usłyszysz dźwięk. Dopiero wtedy box przejmie nową głośność."],
  earNow: ["Jetzt Ohr drücken", "Press an ear now", "Druk nu op een oor", "Appuyez sur une oreille", "Premi ora un orecchio", "Pulsa ahora una oreja", "Naciśnij teraz ucho"],
  earNowText: ["Die Box hat die neue Einstellung noch nicht. Halte ein Ohr etwa 3 Sekunden gedrückt, bis ein Ton kommt.", "The box does not have the new setting yet. Hold one ear for about 3 seconds until you hear a sound.", "De box heeft de nieuwe instelling nog niet. Houd een oor ongeveer 3 seconden ingedrukt tot je een toon hoort.", "La boîte n'a pas encore le nouveau réglage. Appuyez environ 3 secondes sur une oreille jusqu'au son.", "La box non ha ancora la nuova impostazione. Tieni premuto un orecchio per circa 3 secondi fino al suono.", "La caja aún no tiene el nuevo ajuste. Mantén pulsada una oreja unos 3 segundos hasta oír un sonido.", "Box nie ma jeszcze nowego ustawienia. Przytrzymaj ucho około 3 sekundy, aż usłyszysz dźwięk."],
  from: ["Nacht ab", "Night from", "Nacht vanaf", "Nuit dès", "Notte dalle", "Noche desde", "Noc od"],
  to: ["Tag ab", "Day from", "Dag vanaf", "Jour dès", "Giorno dalle", "Día desde", "Dzień od"],
  nightVol: ["Nachts", "At night", "'s Nachts", "La nuit", "Di notte", "De noche", "W nocy"],
  dayVol: ["Tagsüber", "During the day", "Overdag", "Le jour", "Di giorno", "De día", "W dzień"],
  alsoPhones: ["Auch für Kopfhörer", "Headphones too", "Ook voor koptelefoon", "Casque aussi", "Anche cuffie", "También auriculares", "Także słuchawki"],
  ledNight: ["LED nachts", "LED at night", "Led 's nachts", "LED la nuit", "LED di notte", "LED de noche", "LED w nocy"],
  ledDay: ["LED tagsüber", "LED during the day", "Led overdag", "LED le jour", "LED di giorno", "LED de día", "LED w dzień"],
  noFigure: ["Kein Tonie auf der Box", "No Tonie on the box", "Geen Tonie op de box", "Aucun Tonie sur la boîte", "Nessun Tonie sulla box", "Ningún Tonie en la caja", "Brak Tonie na boxie"],
  wakeSelf: ["Wecken geht nur an der Box selbst.", "It can only be woken at the box itself.", "Wekken kan alleen op de box zelf.", "On ne peut la réveiller que sur la boîte.", "Si può svegliare solo dalla box.", "Solo se despierta en la propia caja.", "Obudzić można tylko przy boxie."],
  noLive: ["Live-Verbindung wird aufgebaut", "Connecting live", "Liveverbinding wordt gemaakt", "Connexion en direct", "Connessione live in corso", "Conectando en vivo", "Łączenie na żywo"],
  play: ["Abspielen", "Play", "Afspelen", "Lecture", "Riproduci", "Reproducir", "Odtwórz"],
  pause: ["Pause", "Pause", "Pauze", "Pause", "Pausa", "Pausa", "Pauza"],
  prev: ["Vorheriges Kapitel", "Previous chapter", "Vorig hoofdstuk", "Chapitre précédent", "Capitolo precedente", "Capítulo anterior", "Poprzedni rozdział"],
  volumeNow: ["Lautstärke", "Volume", "Volume", "Volume", "Volume", "Volumen", "Głośność"],
  battery: ["Akku {0}", "Battery {0}", "Batterij {0}", "Batterie {0}", "Batteria {0}", "Batería {0}", "Bateria {0}"],
  charging: ["lädt", "charging", "laadt op", "en charge", "in carica", "cargando", "ładuje się"],
  lowBattery: ["Akku fast leer", "Battery almost empty", "Batterij bijna leeg", "Batterie presque vide", "Batteria quasi scarica", "Batería casi agotada", "Bateria prawie pusta"],
  timer: ["Schlaftimer", "Sleep timer", "Slaaptimer", "Minuterie", "Timer di sonno", "Temporizador", "Wyłącznik czasowy"],
  timerUntil: ["Schläft um {0} ein", "Falls asleep at {0}", "Gaat slapen om {0}", "S'endort à {0}", "Si addormenta alle {0}", "Se duerme a las {0}", "Zaśnie o {0}"],
  alarmAt: ["Wecker klingelt um {0}", "Alarm rings at {0}", "Wekker gaat om {0}", "Le réveil sonne à {0}", "La sveglia suona alle {0}", "La alarma suena a las {0}", "Budzik zadzwoni o {0}"],
  sleepNow: ["Schlafen legen", "Send to sleep", "Laten slapen", "Mettre en veille", "Metti a dormire", "Poner a dormir", "Uśpij"],
  light: ["Lichtring", "Light ring", "Lichtring", "Anneau lumineux", "Anello luminoso", "Anillo de luz", "Pierścień świetlny"],
  bedtime: ["Zur Schlafenszeit", "At bedtime", "Bij bedtijd", "Au coucher", "All'ora della nanna", "A la hora de dormir", "W porze snu"],
  bedtimes: ["Schlafenszeiten aus der App", "Bedtimes from the app", "Bedtijden uit de app", "Couchers de l'application", "Orari della nanna dall'app", "Horas de dormir de la app", "Pory snu z aplikacji"],
  skipping: ["Klapsen", "Tapping", "Tikken", "Taper", "Colpi", "Toques", "Klepanie"],
  scrubbing: ["Kippen", "Tilting", "Kantelen", "Incliner", "Inclinazione", "Inclinar", "Przechylanie"],
  liveHint: ["Gezählt wird, wie lange die Box wirklich spielt.", "Counts how long the box really plays.", "Telt hoe lang de box echt afspeelt.", "Compte la durée réelle de lecture.", "Conta per quanto la box riproduce davvero.", "Cuenta cuánto tiempo reproduce realmente la caja.", "Liczy, jak długo box naprawdę odtwarza."],
  favorites: ["Meist gehört", "Most played", "Meest beluisterd", "Les plus écoutés", "Più ascoltati", "Más escuchados", "Najczęściej słuchane"],
  collapsed: ["Abschnitte anfangs einklappen", "Start with collapsed sections", "Secties eerst inklappen", "Replier les sections au départ", "Sezioni inizialmente chiuse", "Secciones plegadas al inicio", "Na początku zwinięte sekcje"],
  more: ["Weitere Einstellungen", "More settings", "Meer instellingen", "Plus de réglages", "Altre impostazioni", "Más ajustes", "Więcej ustawień"],
  less: ["Weniger anzeigen", "Show less", "Minder tonen", "Afficher moins", "Mostra meno", "Mostrar menos", "Pokaż mniej"],
  notes: ["Das fällt auf", "Worth a look", "Dit valt op", "À noter", "Da notare", "A tener en cuenta", "Warto sprawdzić"],
  pending: ["Einstellungen noch nicht auf der Box", "Settings not on the box yet", "Instellingen nog niet op de box", "Réglages pas encore sur la boîte", "Impostazioni non ancora sulla box", "Ajustes aún no en la caja", "Ustawienia jeszcze nie w boxie"],
  pendingText: ["{0}: Halte ein Ohr etwa 3 Sekunden gedrückt, bis ein Ton kommt.", "{0}: Hold one ear for about 3 seconds until you hear a sound.", "{0}: Houd een oor ongeveer 3 seconden ingedrukt tot je een toon hoort.", "{0} : appuyez environ 3 secondes sur une oreille jusqu'au son.", "{0}: tieni premuto un orecchio per circa 3 secondi fino al suono.", "{0}: mantén pulsada una oreja unos 3 segundos hasta oír un sonido.", "{0}: przytrzymaj ucho około 3 sekundy, aż usłyszysz dźwięk."],
  failedConv: ["Umwandlung hat nicht geklappt", "Conversion failed", "Omzetten mislukt", "Échec de la conversion", "Conversione non riuscita", "La conversión falló", "Konwersja nie powiodła się"],
  wrongFormat: ["Format nicht unterstützt", "Format not supported", "Formaat niet ondersteund", "Format non pris en charge", "Formato non supportato", "Formato no admitido", "Nieobsługiwany format"],
  tooLong: ["Länger als 90 Minuten", "Longer than 90 minutes", "Langer dan 90 minuten", "Plus de 90 minutes", "Più di 90 minuti", "Más de 90 minutos", "Dłużej niż 90 minut"],
  unknownError: ["Unbekannter Fehler", "Unknown error", "Onbekende fout", "Erreur inconnue", "Errore sconosciuto", "Error desconocido", "Nieznany błąd"],
  almost: ["Fast voll", "Almost full", "Bijna vol", "Presque plein", "Quasi pieno", "Casi lleno", "Prawie pełny"],
  tuneOn: ["Tune aktiv", "Tune active", "Tune actief", "Tune actif", "Tune attivo", "Tune activo", "Tune aktywny"],
  stale: ["Cloud nicht erreichbar", "Cloud not reachable", "Cloud niet bereikbaar", "Cloud injoignable", "Cloud non raggiungibile", "Nube no disponible", "Chmura niedostępna"],
  staleText: ["Du siehst den letzten bekannten Stand.", "You see the last known data.", "Je ziet de laatst bekende gegevens.", "Dernières données connues.", "Vedi gli ultimi dati noti.", "Ves los últimos datos conocidos.", "Widzisz ostatnie znane dane."],
  readAll: ["Alle als gelesen markieren", "Mark all as read", "Alles als gelezen markeren", "Tout marquer comme lu", "Segna tutti come letti", "Marcar todo como leído", "Oznacz wszystkie jako przeczytane"],
  creative: ["Kreativ-Tonies", "Creative Tonies", "Creative-Tonies", "Tonies créatifs", "Tonie creativi", "Tonies creativos", "Kreatywne Tonies"],
  freeMin: ["{0} frei", "{0} free", "{0} vrij", "{0} libres", "{0} libero", "{0} libre", "wolne {0}"],
  chapters: ["{0} Kapitel", "{0} chapters", "{0} hoofdstukken", "{0} chapitres", "{0} capitoli", "{0} capítulos", "Rozdziały: {0}"],
  chapter1: ["1 Kapitel", "1 chapter", "1 hoofdstuk", "1 chapitre", "1 capitolo", "1 capítulo", "1 rozdział"],
  empty: ["Noch leer", "Still empty", "Nog leeg", "Encore vide", "Ancora vuoto", "Aún vacío", "Jeszcze pusty"],
  converting: ["Wird umgewandelt", "Converting", "Wordt omgezet", "Conversion en cours", "Conversione in corso", "Convirtiendo", "Trwa konwersja"],
  back: ["Zurück", "Back", "Terug", "Retour", "Indietro", "Atrás", "Wstecz"],
  addFile: ["Datei hochladen", "Upload file", "Bestand uploaden", "Envoyer un fichier", "Carica file", "Subir archivo", "Prześlij plik"],
  record: ["Aufnehmen", "Record", "Opnemen", "Enregistrer", "Registra", "Grabar", "Nagraj"],
  stop: ["Stopp", "Stop", "Stop", "Stop", "Stop", "Parar", "Stop"],
  recording: ["Aufnahme läuft", "Recording", "Opname loopt", "Enregistrement", "Registrazione", "Grabando", "Nagrywanie"],
  recName: ["Aufnahme vom {0}", "Recording of {0}", "Opname van {0}", "Enregistrement du {0}", "Registrazione del {0}", "Grabación del {0}", "Nagranie z {0}"],
  title: ["Titel", "Title", "Titel", "Titre", "Titolo", "Título", "Tytuł"],
  send: ["Auf den Tonie laden", "Put on the Tonie", "Op de Tonie zetten", "Mettre sur le Tonie", "Carica sul Tonie", "Poner en el Tonie", "Wgraj na Tonie"],
  discard: ["Verwerfen", "Discard", "Weggooien", "Annuler", "Scarta", "Descartar", "Odrzuć"],
  micErr: ["Kein Zugriff auf das Mikrofon", "No access to the microphone", "Geen toegang tot de microfoon", "Pas d'accès au micro", "Nessun accesso al microfono", "Sin acceso al micrófono", "Brak dostępu do mikrofonu"],
  uploading: ["{0} wird hochgeladen", "Uploading {0}", "{0} wordt geüpload", "Envoi de {0}", "Caricamento di {0}", "Subiendo {0}", "Przesyłanie: {0}"],
  processing: ["{0} wird an tonies übergeben", "Handing {0} over to tonies", "{0} wordt aan tonies doorgegeven", "Transfert de {0} à tonies", "Invio di {0} a tonies", "Enviando {0} a tonies", "Przekazywanie do tonies: {0}"],
  uploaded: ["Hochgeladen. Stell den Tonie auf die Box und halte ein Ohr 3 Sekunden gedrückt, damit sie den neuen Inhalt lädt.", "Uploaded. Put the Tonie on the box and hold one ear for 3 seconds so it loads the new content.", "Geüpload. Zet de Tonie op de box en houd een oor 3 seconden ingedrukt om de inhoud te laden.", "Envoyé. Posez le Tonie sur la boîte et appuyez 3 secondes sur une oreille pour charger le contenu.", "Caricato. Metti il Tonie sulla box e tieni premuto un orecchio per 3 secondi per caricare il contenuto.", "Subido. Pon el Tonie en la caja y mantén pulsada una oreja 3 segundos para cargar el contenido.", "Przesłano. Postaw Tonie na boxie i przytrzymaj ucho 3 sekundy, aby wczytać nową zawartość."],
  uploadErr: ["Hochladen hat nicht geklappt", "Upload failed", "Uploaden mislukt", "Échec de l'envoi", "Caricamento non riuscito", "Error al subir", "Przesyłanie nie powiodło się"],
  edit: ["Bearbeiten", "Edit", "Bewerken", "Modifier", "Modifica", "Editar", "Edytuj"],
  save: ["Speichern", "Save", "Opslaan", "Enregistrer", "Salva", "Guardar", "Zapisz"],
  cancel: ["Abbrechen", "Cancel", "Annuleren", "Annuler", "Annulla", "Cancelar", "Anuluj"],
  shuffle: ["Mischen", "Shuffle", "Schudden", "Mélanger", "Mescola", "Mezclar", "Wymieszaj"],
  sortAz: ["Nach Titel sortieren", "Sort by title", "Op titel sorteren", "Trier par titre", "Ordina per titolo", "Ordenar por título", "Sortuj według tytułu"],
  clear: ["Leeren", "Empty", "Leegmaken", "Vider", "Svuota", "Vaciar", "Opróżnij"],
  sure: ["Wirklich alles löschen?", "Really delete everything?", "Echt alles wissen?", "Tout supprimer ?", "Eliminare tutto?", "¿Borrar todo?", "Na pewno usunąć wszystko?"],
  moveUp: ["Nach oben: {0}", "Move up: {0}", "Omhoog: {0}", "Monter : {0}", "Sposta su: {0}", "Subir: {0}", "W górę: {0}"],
  moveDown: ["Nach unten: {0}", "Move down: {0}", "Omlaag: {0}", "Descendre : {0}", "Sposta giù: {0}", "Bajar: {0}", "W dół: {0}"],
  del: ["Löschen: {0}", "Delete: {0}", "Wissen: {0}", "Supprimer : {0}", "Elimina: {0}", "Borrar: {0}", "Usuń: {0}"],
  keep: ["Behalten: {0}", "Keep: {0}", "Behouden: {0}", "Garder : {0}", "Conserva: {0}", "Conservar: {0}", "Zachowaj: {0}"],
  live: ["Neues nach vorn", "New content first", "Nieuwe inhoud eerst", "Nouveautés en premier", "Novità all'inizio", "Lo nuevo primero", "Nowe na początku"],
  priv: ["Nur auf eigenen Boxen", "Own boxes only", "Alleen op eigen boxen", "Seulement sur mes boîtes", "Solo sulle proprie box", "Solo en mis cajas", "Tylko na własnych boxach"],
  search: ["Titel oder Serie suchen", "Search title or series", "Titel of serie zoeken", "Chercher un titre ou une série", "Cerca titolo o serie", "Buscar título o serie", "Szukaj tytułu lub serii"],
  sort: ["Sortierung", "Sort order", "Sortering", "Tri", "Ordine", "Orden", "Sortowanie"],
  bySeries: ["Serie", "Series", "Serie", "Série", "Serie", "Serie", "Seria"],
  byTitle: ["Titel", "Title", "Titel", "Titre", "Titolo", "Título", "Tytuł"],
  byNew: ["Neueste zuerst", "Newest first", "Nieuwste eerst", "Plus récents", "Più recenti", "Más recientes", "Najnowsze"],
  byLong: ["Längste zuerst", "Longest first", "Langste eerst", "Plus longs", "Più lunghi", "Más largos", "Najdłuższe"],
  pickOne: ["Zufall", "Random", "Willekeurig", "Au hasard", "A caso", "Al azar", "Losowo"],
  figures: ["{0} Tonies", "{0} Tonies", "{0} Tonies", "{0} Tonies", "{0} Tonies", "{0} Tonies", "Tonies: {0}"],
  showAll: ["Alle {0} anzeigen", "Show all {0}", "Alle {0} tonen", "Afficher les {0}", "Mostra tutti: {0}", "Mostrar los {0}", "Pokaż wszystkie: {0}"],
  nothing: ["Kein Tonie gefunden", "No Tonie found", "Geen Tonie gevonden", "Aucun Tonie trouvé", "Nessun Tonie trovato", "Ningún Tonie encontrado", "Nie znaleziono Tonie"],
  noColl: ["Die Sammlung konnte nicht geladen werden.", "The collection could not be loaded.", "De verzameling kon niet worden geladen.", "La collection n'a pas pu être chargée.", "Impossibile caricare la collezione.", "No se pudo cargar la colección.", "Nie udało się wczytać kolekcji."],
  newSince: ["Neu seit {0}", "New since {0}", "Nieuw sinds {0}", "Nouveau depuis le {0}", "Nuovo dal {0}", "Nuevo desde el {0}", "Nowy od {0}"],
  isNew: ["Neu", "New", "Nieuw", "Nouveau", "Nuovo", "Nuevo", "Nowy"],
  lockIt: ["Im Haushalt behalten", "Keep in the household", "In het huishouden houden", "Garder dans le foyer", "Mantieni in casa", "Mantener en el hogar", "Zachowaj w domu"],
  lockSub: ["Der Tonie wechselt nicht, wenn er auf einer fremden Box steht.", "The Tonie stays yours when it is placed on another box.", "De Tonie blijft van jou, ook op een andere box.", "Le Tonie reste chez vous, même sur une autre boîte.", "Il Tonie resta tuo anche su un'altra box.", "El Tonie sigue siendo tuyo en otra caja.", "Tonie zostaje u ciebie także na innym boxie."],
  removeTune: ["Tune entfernen", "Remove Tune", "Tune verwijderen", "Retirer le Tune", "Rimuovi Tune", "Quitar Tune", "Usuń Tune"],
  usage: ["Wachzeit", "Time awake", "Tijd wakker", "Temps d'éveil", "Tempo di attività", "Tiempo de actividad", "Czas aktywności"],
  usageHint: ["Gezählt wird, wie lange die Box im WLAN ist. Was sie abspielt, meldet eine Box der ersten Generation nicht.", "Counts how long the box is on the WLAN. A first generation box does not report what it plays.", "Telt hoe lang de box op de wifi is. Een box van de eerste generatie meldt niet wat ze afspeelt.", "Compte la durée de présence sur le Wi-Fi. Une boîte de première génération n'indique pas ce qu'elle joue.", "Conta per quanto la box è nel Wi-Fi. Una box di prima generazione non comunica cosa riproduce.", "Cuenta cuánto tiempo está la caja en la wifi. Una caja de primera generación no informa de lo que reproduce.", "Liczy, jak długo box jest w sieci Wi-Fi. Box pierwszej generacji nie zgłasza, co odtwarza."],
  trackerHint: ["Für die Wachzeit braucht die Integration den Gerätetracker der Box, zum Beispiel aus FRITZ!Box Tools. Du kannst ihn in den Optionen der Integration auswählen.", "To record the time awake the integration needs the device tracker of the box, for example from FRITZ!Box Tools. You can choose it in the options of the integration.", "Voor de tijd wakker is de apparaattracker van de box nodig, bijvoorbeeld uit FRITZ!Box Tools. Kies die in de opties van de integratie.", "Le temps d'éveil nécessite le traceur de la boîte, par exemple de FRITZ!Box Tools. Choisissez-le dans les options de l'intégration.", "Per il tempo di attività serve il tracker della box, per esempio da FRITZ!Box Tools. Sceglilo nelle opzioni dell'integrazione.", "Para el tiempo de actividad se necesita el rastreador de la caja, por ejemplo de FRITZ!Box Tools. Elígelo en las opciones de la integración.", "Do pomiaru potrzebny jest tracker boxa, na przykład z FRITZ!Box Tools. Wybierz go w opcjach integracji."],
  openOptions: ["Integration öffnen", "Open integration", "Integratie openen", "Ouvrir l'intégration", "Apri integrazione", "Abrir integración", "Otwórz integrację"],
  d7: ["7 Tage", "7 days", "7 dagen", "7 jours", "7 giorni", "7 días", "7 dni"],
  d30: ["30 Tage", "30 days", "30 dagen", "30 jours", "30 giorni", "30 días", "30 dni"],
  d365: ["12 Monate", "12 months", "12 maanden", "12 mois", "12 mesi", "12 meses", "12 miesięcy"],
  range: ["Zeitraum", "Period", "Periode", "Période", "Periodo", "Periodo", "Okres"],
  noHist: ["Noch keine Aufzeichnung. Die ersten Werte erscheinen nach etwa einer Stunde.", "No recording yet. The first values appear after about an hour.", "Nog geen opname. De eerste waarden verschijnen na ongeveer een uur.", "Pas encore de données. Les premières valeurs arrivent après environ une heure.", "Ancora nessun dato. I primi valori arrivano dopo circa un'ora.", "Aún no hay datos. Los primeros valores aparecen tras una hora.", "Brak danych. Pierwsze wartości pojawią się po około godzinie."],
  perDay: ["Pro Tag im Schnitt", "Daily average", "Gemiddeld per dag", "Moyenne par jour", "Media al giorno", "Media diaria", "Średnio dziennie"],
  total: ["Zusammen", "In total", "Totaal", "Au total", "In totale", "En total", "Łącznie"],
  longest: ["Längster Tag", "Longest day", "Langste dag", "Jour le plus long", "Giorno più lungo", "Día más largo", "Najdłuższy dzień"],
  active: ["Aktive Tage", "Active days", "Actieve dagen", "Jours actifs", "Giorni attivi", "Días activos", "Aktywne dni"],
  ofDays: ["von {0}", "of {0}", "van {0}", "sur {0}", "su {0}", "de {0}", "z {0}"],
  before: ["{0} zum Zeitraum davor", "{0} vs. the period before", "{0} t.o.v. de periode ervoor", "{0} par rapport à avant", "{0} rispetto a prima", "{0} respecto a antes", "{0} do poprzedniego okresu"],
  course: ["Verlauf", "History", "Verloop", "Évolution", "Andamento", "Evolución", "Przebieg"],
  hours: ["Beliebte Uhrzeiten", "Favourite times", "Favoriete tijden", "Heures favorites", "Orari preferiti", "Horas favoritas", "Ulubione pory"],
  hoursSub: ["Durchschnitt in Minuten je Stunde", "Average minutes per hour", "Gemiddelde minuten per uur", "Moyenne en minutes par heure", "Media in minuti per ora", "Media de minutos por hora", "Średnio minut na godzinę"],
  series: ["Größte Serien", "Largest series", "Grootste series", "Séries principales", "Serie principali", "Series principales", "Największe serie"],
  playTime: ["Spielzeit", "Playing time", "Speeltijd", "Durée", "Durata", "Duración", "Czas trwania"],
  longestTonie: ["Längster Tonie", "Longest Tonie", "Langste Tonie", "Tonie le plus long", "Tonie più lungo", "Tonie más largo", "Najdłuższy Tonie"],
  since: ["Neu in 12 Monaten", "New in 12 months", "Nieuw in 12 maanden", "Nouveaux en 12 mois", "Nuovi in 12 mesi", "Nuevos en 12 meses", "Nowe w 12 miesięcy"],
  box: ["Toniebox", "Toniebox", "Toniebox", "Toniebox", "Toniebox", "Toniebox", "Toniebox"],
  tonie: ["Kreativ-Tonie", "Creative Tonie", "Creative-Tonie", "Tonie créatif", "Tonie creativo", "Tonie creativo", "Kreatywny Tonie"],
  noBox: ["Keine Toniebox im Konto", "No Toniebox in the account", "Geen Toniebox in het account", "Aucune Toniebox dans le compte", "Nessuna Toniebox nell'account", "Ninguna Toniebox en la cuenta", "Brak Tonieboxa na koncie"],
};
const langIndex = (lang) => { const i = LANGS.indexOf(String(lang || "en").toLowerCase().split(/[-_]/)[0]); return i < 0 ? 1 : i; };
const texts = LANGS.map((_, i) => Object.fromEntries(Object.entries(TEXT).map(([k, v]) => [k, v[i]])));

const esc = (v) => String(v ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);
const fill = (s, ...v) => s.replace(/\{(\d)\}/g, (_, i) => v[i] ?? "");
const icon = (n, c = "") => `<svg class="i ${c}" viewBox="0 0 24 24" aria-hidden="true"><path d="${ICON[n]}"/></svg>`;
const gone = (s) => !s || s.state === "unavailable" || s.state === "unknown";

/** Adds up hourly minutes to days, weekdays and hours in the given time zone. Exported for tests. */
export function sumUsage(rows, zone) {
  const fmt = new Intl.DateTimeFormat("en-CA", { timeZone: zone, year: "numeric", month: "2-digit", day: "2-digit", hour: "2-digit", hourCycle: "h23", weekday: "short" });
  const days = new Map(), grid = Array.from({ length: 7 }, () => Array(24).fill(0));
  for (const r of rows) {
    const p = Object.fromEntries(fmt.formatToParts(r.start).map((x) => [x.type, x.value])), key = `${p.year}-${p.month}-${p.day}`, m = Math.max(0, r.change || 0);
    days.set(key, (days.get(key) || 0) + m);
    grid[["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"].indexOf(p.weekday)][Number(p.hour)] += m;
  }
  return { days, grid };
}
/** The last n calendar days as keys, oldest first. Works on calendar dates, so clock changes do not matter. */
export function lastDays(n, zone, now = Date.now()) {
  const today = new Intl.DateTimeFormat("en-CA", { timeZone: zone, year: "numeric", month: "2-digit", day: "2-digit" }).format(now), base = Date.parse(`${today}T00:00:00Z`);
  return Array.from({ length: n }, (_, i) => new Date(base - (n - 1 - i) * DAY).toISOString().slice(0, 10));
}
/** Moves a chapter in a list of ids. */
export function shift(ids, id, by) {
  const i = ids.indexOf(id), j = i + by; if (i < 0 || j < 0 || j >= ids.length) return ids;
  const out = [...ids]; [out[i], out[j]] = [out[j], out[i]]; return out;
}

const STYLE = `
:host { display:block; --good:#0a7d5f; --medium:#a86400; --bad:#c9302a; --play:#c2410c; --h0:#fde3d3; --h1:#f9b48b; --h2:#e8763b; --h3:#a83a0a;
  --ink:var(--primary-text-color,#16242b); --muted:var(--secondary-text-color,#5b6a72); --surface:var(--ha-card-background,var(--card-background-color,#fff));
  --accent:var(--primary-color,#0288d1); --line:color-mix(in srgb,var(--ink) 13%,transparent); --tint:color-mix(in srgb,var(--ink) 5%,var(--surface)); }
:host([dark]) { --good:#37d3ab; --medium:#ffc04a; --bad:#ff7169; --play:#fb8a4c; --h0:#4a2c1d; --h1:#8a4420; --h2:#d9692f; --h3:#ffb98f; }
* { box-sizing:border-box; }
ha-card { display:block; overflow:clip; color:var(--ink); background:var(--surface); border-radius:var(--ha-card-border-radius,12px); font-family:var(--ha-font-family-body,var(--primary-font-family,system-ui,sans-serif)); font-size:14px; line-height:1.45; container-type:inline-size; }
button,input,select { font:inherit; color:inherit; } button { cursor:pointer; } button:disabled { opacity:.45; cursor:default; }
:is(button,input,select,audio):focus-visible { outline:2px solid var(--accent); outline-offset:2px; }
h2,h3,h4,p { margin:0; } [hidden] { display:none !important; }
.i { flex:none; width:20px; height:20px; fill:currentColor; } .wrap { padding:20px; }
.head { display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:12px; }
h2 { font-size:20px; font-weight:600; line-height:1.25; overflow-wrap:anywhere; } h3 { font-size:16px; font-weight:600; } .sub { color:var(--muted); }
section { margin-top:28px; } section.shut { margin-top:8px; } section.shut .fold { margin-block:0; }
.fold { display:flex; align-items:center; gap:6px; min-height:40px; margin:-8px 0 0 -6px; padding:6px 12px 6px 2px; line-height:1.3; border:0; border-radius:20px; background:none; font-size:inherit; font-weight:inherit; text-align:left; overflow-wrap:anywhere; } :is(h2,h3):has(.fold) { min-width:0; } .fold:hover { background:var(--tint); } .fold small { font-size:13px; font-weight:400; color:var(--muted); }
.chev .i { transition:transform .15s; } .chev[aria-expanded=false] .i { transform:rotate(-90deg); } .fold .i { color:var(--muted); }
.btop > .chev { align-self:flex-start; margin:-6px -8px 0 -8px; } .btop > .bname { flex:1; } .box.shut { padding:12px 18px; } .box.shut .btop { align-items:center; gap:12px; } .box.shut .bimg { width:48px; height:48px; } .box.shut .bimg .i { width:32px; height:32px; } .box.shut .bname h3 { font-size:16px; } .box.shut .stat { margin-top:0; } .box.shut .btop > .chev { align-self:center; margin:0 -8px 0 0; }
.split { display:flex; align-items:center; gap:4px; } .split .tog { flex:1; min-width:0; } .split .chev { order:-1; margin-left:-10px; } .sechead { display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:8px 12px; }
.seg { display:inline-flex; flex-wrap:wrap; padding:3px; border-radius:20px; background:var(--tint); }
.seg button { min-height:36px; padding:0 14px; border:0; border-radius:17px; background:none; }
.seg button[aria-pressed=true] { background:var(--surface); box-shadow:0 1px 3px rgba(0,0,0,.25); font-weight:600; }
.seg.wide { display:flex; flex-wrap:nowrap; background:color-mix(in srgb,var(--ink) 7%,var(--surface)); } .seg.wide button { flex:1; min-width:0; min-height:40px; padding:0 4px; }
.btn { display:inline-flex; align-items:center; justify-content:center; gap:8px; min-height:40px; padding:0 16px; border:0; border-radius:20px; background:color-mix(in srgb,var(--ink) 8%,var(--surface)); font-weight:600; } .btn:hover:not(:disabled) { background:color-mix(in srgb,var(--ink) 13%,var(--surface)); }
.btn.main { background:var(--ink); color:var(--surface); } .btn.main:hover:not(:disabled) { background:color-mix(in srgb,var(--ink) 85%,var(--surface)); } .btn.danger { color:var(--bad); }
.row-btn { display:flex; flex-wrap:wrap; gap:8px; margin-top:14px; }
.sq { display:grid; place-items:center; flex:none; width:40px; height:40px; padding:0; border:0; border-radius:50%; background:none; color:var(--muted); } .sq:hover:not(:disabled) { background:var(--tint); color:var(--ink); }
.link { min-height:40px; padding:0; border:0; background:none; font-weight:600; text-decoration:underline; text-underline-offset:3px; text-align:left; }
.boxes { display:grid; grid-template-columns:repeat(auto-fit,minmax(min(100%,380px),1fr)); gap:14px; margin-top:16px; align-items:start; }
.box { min-width:0; padding:18px; border-radius:20px; background:var(--tint); }
.btop { display:flex; align-items:center; gap:16px; } .bimg { flex:none; width:84px; height:84px; display:grid; place-items:center; color:var(--muted); } .bimg img { width:100%; height:100%; object-fit:contain; } .bimg .i { width:52px; height:52px; }
.bname { min-width:0; } .bname h3 { font-size:20px; line-height:1.25; overflow-wrap:anywhere; } .stat { display:flex; align-items:center; gap:8px; margin-top:4px; padding:0; border:0; background:none; text-align:left; } .dot { flex:none; width:10px; height:10px; border-radius:50%; background:var(--muted); opacity:.5; } .dot.on { background:var(--good); opacity:1; }
.player { margin-top:14px; padding:14px; border-radius:16px; background:var(--surface); } .now { display:flex; align-items:center; gap:14px; } .now > div { flex:1; min-width:0; } .now b { display:block; font-size:16px; font-weight:600; line-height:1.3; overflow-wrap:anywhere; } .now small { display:block; font-size:13px; color:var(--muted); overflow-wrap:anywhere; }
.times { display:flex; justify-content:space-between; margin-top:4px; font-size:12px; color:var(--muted); font-variant-numeric:tabular-nums; } .keys { display:flex; align-items:center; justify-content:center; gap:14px; margin-top:6px; } .keys .sq { width:44px; height:44px; color:var(--ink); } .keys .go { width:56px; height:56px; background:var(--ink); color:var(--surface); } .keys .go:hover:not(:disabled) { background:color-mix(in srgb,var(--ink) 85%,var(--surface)); color:var(--surface); } .keys .go .i { width:28px; height:28px; }
.rng { display:flex; align-items:center; gap:12px; min-height:40px; } .rng input { flex:1; min-width:0; height:32px; margin:0; accent-color:var(--play); } .rng output { flex:none; width:46px; text-align:right; font-variant-numeric:tabular-nums; } .ctl .row-btn { margin-top:8px; } .rank .pic { width:40px; height:40px; } .fav { display:flex; align-items:center; gap:12px; } .fav > div { flex:1; min-width:0; }
.ctl { margin-top:16px; } .ctl > label,.ctl > .lab { display:flex; align-items:center; gap:8px; margin-bottom:6px; font-weight:600; } .ctl .i { color:var(--muted); }
.tog { display:flex; align-items:center; gap:14px; width:100%; min-height:52px; padding:8px 0; border:0; background:none; text-align:left; } .tog > span:first-child { flex:1; min-width:0; } .tog b { display:block; font-weight:600; } .tog small { display:block; font-size:13px; color:var(--muted); }
.sw { flex:none; position:relative; width:46px; height:28px; border-radius:14px; background:color-mix(in srgb,var(--ink) 28%,var(--surface)); } .sw::after { content:""; position:absolute; top:3px; left:3px; width:22px; height:22px; border-radius:50%; background:#fff; box-shadow:0 1px 2px rgba(0,0,0,.35); transition:transform .15s; } [aria-checked=true] .sw { background:var(--good); } [aria-checked=true] .sw::after { transform:translateX(18px); }
.note.ear { padding:12px 0; } .lines { margin-top:14px; border-top:1px solid var(--line); } .lines > * + * { border-top:1px solid var(--line); }
.two { display:grid; grid-template-columns:repeat(auto-fit,minmax(min(100%,125px),1fr)); gap:12px 14px; padding:12px 0; } .field { min-width:0; } .field span { display:block; margin-bottom:4px; font-size:13px; color:var(--muted); }
input[type=time],input[type=text],input[type=search],select { width:100%; min-height:42px; padding:0 12px; border:1px solid var(--line); border-radius:12px; background:var(--surface); color:var(--ink); }
.notes { margin:10px 0 0; padding:0; list-style:none; border-radius:14px; background:var(--tint); } .notes li + li { border-top:1px solid var(--line); }
.note { display:flex; gap:12px; padding:12px 14px; } .note b { display:block; font-weight:600; } .note span { color:var(--muted); overflow-wrap:anywhere; } .note .i { margin-top:1px; } .s-bad { color:var(--bad); } .s-warn { color:var(--medium); } .s-info { color:var(--muted); } .s-ok { color:var(--good); }
.tiles { display:grid; grid-template-columns:repeat(auto-fill,minmax(min(100%,250px),1fr)); gap:14px; margin-top:10px; }
.tile { display:flex; align-items:center; gap:14px; min-width:0; padding:14px; border:0; border-radius:16px; background:var(--tint); text-align:left; } .tile:hover { background:color-mix(in srgb,var(--ink) 8%,var(--surface)); }
.pic { flex:none; width:64px; height:64px; display:grid; place-items:center; color:var(--muted); } .pic img { width:100%; height:100%; object-fit:contain; } .pic .i { width:40px; height:40px; } .tile > span:last-child { flex:1; min-width:0; } .tile b { display:block; font-size:16px; font-weight:600; line-height:1.3; overflow-wrap:anywhere; } .tile small { display:block; font-size:13px; color:var(--muted); }
.meter { display:block; height:6px; margin-top:8px; border-radius:3px; background:var(--line); overflow:hidden; } .meter i { display:block; height:100%; border-radius:3px; background:var(--play); }
.crumb { display:inline-flex; align-items:center; gap:6px; min-height:40px; margin:-8px 0 8px -4px; padding:0 12px 0 4px; border:0; border-radius:20px; background:none; font-weight:600; } .crumb:hover { background:var(--tint); }
.big { display:flex; align-items:center; gap:18px; } .big .pic { width:112px; height:112px; } .big .pic .i { width:64px; height:64px; } .big > div:last-child { flex:1; min-width:0; } .big h2 { font-size:22px; } .big .meter { max-width:360px; }
.list { margin:10px 0 0; padding:0; list-style:none; counter-reset:c; } .list li { display:flex; align-items:center; gap:12px; min-height:48px; padding:6px 0; border-top:1px solid var(--line); } .list li:first-child { border-top:0; } .list .no { flex:none; width:22px; color:var(--muted); text-align:right; font-variant-numeric:tabular-nums; } .list .tt { flex:1; min-width:0; overflow-wrap:anywhere; } .list em { flex:none; font-style:normal; color:var(--muted); font-variant-numeric:tabular-nums; }
.list li.edit { gap:4px; } .list li.edit input { flex:1; min-width:0; } .list li.out input { text-decoration:line-through; opacity:.55; }
.panel { margin-top:14px; padding:16px; border-radius:16px; background:var(--tint); } .panel audio { display:block; width:100%; margin:12px 0; } .rec { display:flex; align-items:center; gap:12px; } .rec b { font-size:24px; font-weight:600; font-variant-numeric:tabular-nums; } .pulse { width:14px; height:14px; border-radius:50%; background:var(--bad); animation:p 1.2s infinite; } @keyframes p { 50% { opacity:.25; } }
.tools { display:grid; grid-template-columns:minmax(0,1fr) auto auto; gap:10px; margin-top:16px; } .tools select { width:auto; max-width:180px; }
.figs { display:grid; grid-template-columns:repeat(auto-fill,minmax(118px,1fr)); gap:10px; margin-top:14px; }
.fig { position:relative; display:flex; flex-direction:column; align-items:center; min-width:0; padding:12px 8px; border:0; border-radius:16px; background:var(--tint); text-align:center; } .fig:hover { background:color-mix(in srgb,var(--ink) 8%,var(--surface)); } .fig .pic { width:88px; height:88px; } .fig .pic .i { width:52px; height:52px; } .fig b { margin-top:8px; font-weight:600; line-height:1.3; overflow-wrap:anywhere; hyphens:auto; } .fig small { font-size:13px; color:var(--muted); overflow-wrap:anywhere; hyphens:auto; }
.tag { position:absolute; top:8px; left:8px; padding:1px 8px; border-radius:10px; background:var(--ink); color:var(--surface); font-size:12px; font-weight:600; } .lk { position:absolute; top:8px; right:8px; width:16px; height:16px; color:var(--muted); }
.facts { display:grid; grid-template-columns:repeat(auto-fit,minmax(140px,1fr)); gap:16px 20px; margin-top:14px; } .fact { min-width:0; } .fact span { display:block; font-size:13px; color:var(--muted); } .fact b { display:block; font-size:22px; font-weight:600; line-height:1.3; overflow-wrap:anywhere; font-variant-numeric:tabular-nums; } .fact b.txt { font-size:16px; } .fact small { display:block; font-size:13px; color:var(--muted); overflow-wrap:anywhere; }
.pick { margin-top:16px; } .hint { margin-top:10px; font-size:13px; color:var(--muted); }
.chart { position:relative; height:150px; margin:14px 0 0 44px; } .gl { position:absolute; left:0; right:0; border-top:1px solid var(--line); } .gl span { position:absolute; right:calc(100% + 8px); top:0; transform:translateY(-50%); font-size:12px; color:var(--muted); white-space:nowrap; } .bars { position:absolute; inset:0; display:flex; align-items:flex-end; gap:clamp(1px,.6%,6px); } .bars i { position:relative; flex:1; height:100%; } .bars i::after { content:""; position:absolute; left:0; right:0; bottom:0; height:var(--v); border-radius:4px 4px 0 0; background:var(--play); } .bars i:hover::after,.bars i.sel::after { background:var(--ink); }
.xs { position:relative; height:18px; margin:4px 0 0 44px; font-size:12px; color:var(--muted); } .xs span { position:absolute; transform:translateX(-50%); white-space:nowrap; } .read { min-height:20px; margin-top:8px; font-size:13px; color:var(--muted); } .read b { color:var(--ink); font-weight:600; }
.heat { display:grid; grid-template-columns:auto repeat(24,minmax(0,1fr)); gap:2px; margin-top:12px; align-items:center; font-size:12px; color:var(--muted); } .heat i { height:22px; border-radius:3px; background:var(--tint); } .heat .h0 { background:var(--h0); } .heat .h1 { background:var(--h1); } .heat .h2 { background:var(--h2); } .heat .h3 { background:var(--h3); } .heat span { padding-right:6px; } .heat .hr { padding:0; white-space:nowrap; }
.legend { display:flex; flex-wrap:wrap; gap:4px 14px; margin-top:10px; font-size:13px; color:var(--muted); } .legend span { display:inline-flex; align-items:center; gap:6px; } .legend i { width:14px; height:14px; border-radius:3px; }
.rank { margin:10px 0 0; } .rank div { padding:8px 0; } .rank dt { display:flex; justify-content:space-between; gap:12px; } .rank dt b { font-weight:600; overflow-wrap:anywhere; } .rank dd { margin:0; }
.msg { padding:48px 20px; text-align:center; color:var(--muted); } .msg b { display:block; color:var(--ink); font-size:16px; } .load { padding:28px 0; color:var(--muted); }
@container (max-width:480px) { .wrap { padding:16px; } .box { padding:16px; } .facts { grid-template-columns:1fr 1fr; } .big .pic { width:88px; height:88px; } .figs { grid-template-columns:repeat(auto-fill,minmax(100px,1fr)); } .fig .pic { width:72px; height:72px; } .tools { grid-template-columns:minmax(0,1fr) auto; } .tools input { grid-column:1/-1; } .tools select { width:100%; max-width:none; } .heat i { height:18px; border-radius:2px; } .heat { gap:1px; } }
@media (prefers-reduced-motion:reduce) { * { transition:none !important; animation:none !important; } }
`;

/* Home Assistant provides HTMLElement; the fallback lets Node import the calculations for tests. */
const Base = globalThis.HTMLElement || class {};
const uiLang = () => document.querySelector("home-assistant")?.hass?.language || document.documentElement.lang || navigator.language;

/** Folded sections by card type, for example {"overview:creative": true}. */
let foldedNow = null;
const folded = () => { if (!foldedNow) { try { foldedNow = JSON.parse(localStorage.getItem(`${DOMAIN}_folded`)) || {}; } catch { foldedNow = {}; } } return foldedNow; };
const saveFolded = (key, value) => { folded()[key] = value; try { localStorage.setItem(`${DOMAIN}_folded`, JSON.stringify(foldedNow)); } catch { /* private mode: kept until the page closes */ } };

class ToniesCard extends Base {
  /** Which parts a card offers. Overwritten by the smaller cards. */
  static views = ["overview", "collection", "analysis"];
  static getStubConfig() { return {}; }
  static getConfigForm() {
    const t = texts[langIndex(uiLang())], views = this.views, schema = [{ name: "title", selector: { text: {} } }];
    const device = (name, ...models) => schema.push({ name, selector: { device: { filter: models.map((model) => ({ integration: DOMAIN, model })) } } });
    if (views.length > 1) schema.push({ name: "view", selector: { select: { mode: "dropdown", options: views.map((value) => ({ value, label: t[value] })) } } });
    if (views[0] === "box") device("box", "Toniebox", "Toniebox 2"); if (views[0] === "tonie") device("tonie", "Kreativ-Tonie"); else schema.push({ name: "collapsed", selector: { boolean: {} } });
    return { schema, computeLabel: (s) => ({ title: t.title, view: t.view, box: t.box, tonie: t.tonie, collapsed: t.collapsed })[s.name] };
  }

  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._config = {}; this._slots = new Map(); this._history = new Map(); this._range = 30; this._sort = "bySeries"; this._query = ""; this._open = new Set(); this._limit = 60;
    this.shadowRoot.innerHTML = `<style>${STYLE}</style><ha-card><div class="wrap"></div></ha-card><input type="file" accept="${ACCEPT}" multiple hidden>`;
    this._wrap = this.shadowRoot.querySelector(".wrap"); this._file = this.shadowRoot.querySelector("input[type=file]");
    this._wrap.addEventListener("click", (e) => this._click(e)); this._wrap.addEventListener("change", (e) => this._change(e)); this._wrap.addEventListener("input", (e) => this._input(e));
    this._wrap.addEventListener("pointerover", (e) => this._hover(e)); this._wrap.addEventListener("error", (e) => { if (e.target.tagName === "IMG") e.target.closest(".pic,.bimg").innerHTML = icon(e.target.closest(".bimg") ? "box" : "figure"); }, true);
    this._file.addEventListener("change", () => { const l = [...this._file.files]; this._file.value = ""; this._uploadAll(l.map((f) => [f, f.name.replace(/\.[^.]+$/, "")])); });
  }

  setConfig(config) {
    if (!config || typeof config !== "object") throw new Error("Invalid configuration");
    const views = this.constructor.views;
    this._config = config; this._view = views.includes(config.view) ? config.view : views[0]; this._tonie = null; this._figure = null; this._draft = null; this._draw();
  }
  set hass(hass) {
    const old = this._hass; this._hass = hass; this.toggleAttribute("dark", Boolean(hass?.themes?.darkMode));
    if (old?.connection !== hass.connection) { this._unsubscribe(); this._subscribe(); }
    if (old && this._data && old.language === hass.language && old.locale === hass.locale && !this._watch.some((id) => old.states[id] !== hass.states[id])) return;
    this._schedule();
  }
  get hass() { return this._hass; }
  connectedCallback() { this._subscribe(); this._timer = setInterval(() => { if (!document.hidden && this._view === "analysis") this._schedule(); }, 5 * 60e3); this._second = setInterval(() => this._tick(), 1000); this._schedule(); }
  disconnectedCallback() { clearInterval(this._timer); clearInterval(this._second); this._unsubscribe(); this._stopMic(); }
  getCardSize() { return 8; }
  getGridOptions() { return { columns: 12, min_columns: 6 }; }
  _schedule() { if (this._frame) return; this._frame = requestAnimationFrame(() => { this._frame = null; this._draw(); }); }

  /* ---------- data ---------- */
  async _subscribe() {
    if (this._sub || !this._hass?.connection || !this.isConnected) return;
    const sub = this._sub = this._hass.connection.subscribeMessage((m) => {
      if (m.data) { this._data = m.data; this._watch = [...m.data.boxes, ...m.data.creatives].flatMap((x) => Object.values(x.entities)); }
      if (m.collection) this._collection = m.collection;
      this._missing = false; this._schedule();
    }, { type: `${DOMAIN}/subscribe` });
    try { await sub; } catch { if (this._sub === sub) { this._sub = null; this._missing = true; this._schedule(); } }
  }
  _unsubscribe() { const s = this._sub; this._sub = null; s?.then((f) => f()).catch(() => {}); }
  _watch = [];
  _collection = [];

  get t() { return texts[langIndex(this._hass?.locale?.language || this._hass?.language)]; }
  get _lang() { return this._hass?.locale?.language || this._hass?.language || "en"; }
  get _zone() { return this._hass?.locale?.time_zone === "server" ? this._hass.config?.time_zone : undefined; }
  _n(v, d = 0) { return new Intl.NumberFormat(this._lang, { minimumFractionDigits: d, maximumFractionDigits: d }).format(v); }
  _date(ms, o) { return new Intl.DateTimeFormat(this._lang, { timeZone: this._zone, ...o }).format(ms); }
  _clock(ms) { const f = this._hass.locale?.time_format; return this._date(ms, { hour: "2-digit", minute: "2-digit", hour12: f === "12" ? true : f === "24" ? false : undefined }); }
  _hhmm(text) { const [h, m] = text.split(":"); return new Intl.DateTimeFormat(this._lang, { timeZone: "UTC", hour: "2-digit", minute: "2-digit", hour12: this._hass.locale?.time_format === "12" ? true : this._hass.locale?.time_format === "24" ? false : undefined }).format(Date.UTC(2020, 0, 1, h, m)); }
  _dayText(key, o = { day: "numeric", month: "short" }) { return new Intl.DateTimeFormat(this._lang, { timeZone: "UTC", ...o }).format(Date.parse(`${key}T12:00:00Z`)); }
  /** 95 → "1 h 35 min" */
  _min(m) { const x = Math.round(m); return x < 60 ? `${x} min` : `${Math.floor(x / 60)} h${x % 60 ? ` ${x % 60} min` : ""}`; }
  _len(s) { const x = Math.round(s); return `${Math.floor(x / 60)}:${String(x % 60).padStart(2, "0")}`; }
  _ago(ms) { const d = lastDays(2, this._zone), k = lastDays(1, this._zone, ms)[0], rel = new Intl.RelativeTimeFormat(this._lang, { numeric: "auto" }); return k === d[1] ? this._clock(ms) : k === d[0] ? `${rel.format(-1, "day")}, ${this._clock(ms)}` : this._date(ms, { day: "numeric", month: "short", ...(Date.now() - ms > 300 * DAY ? { year: "numeric" } : {}) }); }
  _st(x, key) { const id = x.entities[key]; return id ? this._hass.states[id] : null; }
  _val(x, key) { const s = this._st(x, key); return gone(s) ? null : s.state; }
  _count(n) { return n === 1 ? this.t.chapter1 : fill(this.t.chapters, this._n(n)); }

  _boxes() { const l = this._data.boxes; return this._config.box ? l.filter((b) => b.device === this._config.box) : l; }
  _creative() { const l = this._data.creatives, one = this.constructor.views[0] === "tonie"; return one ? (this._config.tonie ? l.find((c) => c.device === this._config.tonie) : l[0]) : l.find((c) => c.id === this._tonie); }

  /* ---------- folding ---------- */
  /** What was folded by hand is kept per browser. Without that the option of the card decides. */
  _shut(key, byOption = true) { const x = folded()[`${this.constructor.views[0]}:${key}`]; return x ?? (byOption && this._config.collapsed === true); }
  _fold(key) { const byOption = !key.startsWith("chapters"); saveFolded(`${this.constructor.views[0]}:${key}`, !this._shut(key, byOption)); this._draw(); }
  _chev(key, shut, label) { return `<button class="sq chev" data-act="fold" data-v="${esc(key)}" data-key="fold-${esc(key)}" aria-expanded="${!shut}" aria-label="${esc(label)}">${icon("down")}</button>`; }
  _foldHead(key, title, shut, count = "") { return `<button class="fold chev" data-act="fold" data-v="${key}" data-key="fold-${key}" aria-expanded="${!shut}">${icon("down")}<span>${title}</span>${shut && count !== "" ? `<small>${count}</small>` : ""}</button>`; }
  /** A section whose heading folds it. `side` stands beside the heading while it is open. */
  _sec(key, title, body, { count = "", side = "", byOption = true, open = false } = {}) {
    const shut = !open && this._shut(key, byOption);
    return `<section class="${shut ? "shut" : ""}"><div class="sechead"><h3>${this._foldHead(key, title, shut, count)}</h3>${shut ? "" : side}</div>${shut ? "" : body}</section>`;
  }

  /* ---------- drawing ---------- */
  _draw() {
    if (!this._hass) return;
    const t = this.t, msg = (a, b = "") => this._patch([["msg", `<div class="msg"><b>${a}</b><p>${b}</p></div>`]]), d = this._data;
    if (this._missing) return msg(t.missing, t.missingText);
    if (!d) return msg(t.loading);
    if (!d.configured) return msg(t.missing, t.missingText);
    if (!d.loaded) return msg(t.notLoaded, t.notLoadedText);
    const views = this.constructor.views, v = this._view, parts = [];
    if (v === "tonie") { const c = this._creative(); if (!c) return msg(t.gone, t.goneText); return this._patch(this._drawTonie(c, false)); }
    if (this._tonie) { const c = this._creative(); if (c) return this._patch(this._drawTonie(c, true)); this._tonie = null; }
    if (this._figure) { const f = this._collection.find((x) => x.id === this._figure); if (f) return this._patch(this._drawFigure(f)); this._figure = null; }
    if (v === "box" && !this._boxes().length) return msg(this._config.box ? t.gone : t.noBox, this._config.box ? t.goneText : "");
    const title = this._config.title ?? (views.length > 1 ? "Tonies" : v === "collection" ? t.collection : "");
    if (title || views.length > 1) parts.push(["head", `<div class="head"><h2>${title && v === "collection" && views.length === 1 ? this._foldHead("figs", esc(title), this._shut("figs")) : esc(title)}</h2>${views.length > 1 ? this._seg(t.view, views.map((k) => [k, t[k]]), v, "view") : ""}</div>`]);
    if (v === "overview" || v === "box") parts.push(...this._drawBoxes(v === "overview")); else if (v === "collection") parts.push(...this._drawCollection()); else parts.push(...this._drawAnalysis());
    this._patch(parts);
    const search = this._wrap.querySelector("[data-search]"), sort = this._wrap.querySelector("[data-sort]"); // both survive a look at a figure
    if (search && search !== this.shadowRoot.activeElement) search.value = this._query; if (sort) sort.value = this._sort; this._tick();
  }
  /** Replaces only the parts whose markup changed, so focus and scrolling survive live updates. */
  _patch(parts) {
    const keys = parts.map((p) => p[0]).join("|");
    if (keys !== this._keys) { this._wrap.textContent = ""; this._slots.clear(); this._keys = keys; }
    for (const [key, html] of parts) {
      let slot = this._slots.get(key);
      if (!slot) { slot = { el: document.createElement("div") }; this._slots.set(key, slot); this._wrap.append(slot.el); }
      if (slot.html === html) continue;
      const f = this.shadowRoot.activeElement, inside = f && slot.el.contains(f);
      if (inside && f.type === "range" && Date.now() - (this._held || 0) < 1000) { setTimeout(() => this._schedule(), 1100); continue; }
      if (inside && ["time", "text"].includes(f.type)) { f.addEventListener("blur", () => setTimeout(() => this._schedule(), 400), { once: true }); continue; } // do not disturb typing
      const name = inside ? f.dataset.key : null;
      slot.el.innerHTML = html; slot.html = html;
      if (name) slot.el.querySelector(`[data-key="${CSS.escape(name)}"]`)?.focus({ preventScroll: true });
    }
  }
  _seg(label, options, value, act, wide = false, extra = "", disabled = false) { return `<div class="seg ${wide ? "wide" : ""}" role="group" aria-label="${esc(label)}">${options.map(([k, text]) => `<button data-act="${act}" data-v="${esc(k)}" ${extra} data-key="${act}-${esc(k)}-${esc(extra)}" aria-pressed="${String(k) === String(value)}" ${disabled ? "disabled" : ""}>${text}</button>`).join("")}</div>`; }
  _pic(url, name) { return url ? `<img src="${esc(url)}" alt="" loading="lazy" decoding="async">` : icon(name); }
  _toggle(x, key, title, sub = "") { const s = this._st(x, key); return s ? `<button class="tog" role="switch" data-act="toggle" data-e="${esc(s.entity_id)}" data-key="${esc(s.entity_id)}" aria-checked="${s.state === "on"}" ${gone(s) ? "disabled" : ""}><span><b>${title}</b>${sub ? `<small>${sub}</small>` : ""}</span><span class="sw"></span></button>` : ""; }
  _choice(x, key, options) { const s = this._st(x, key); return s ? this._seg(s.attributes.friendly_name || key, options, s.state, "select", true, `data-e="${esc(s.entity_id)}"`, gone(s)) : ""; }
  _vols() { return ["25", "50", "75", "100"].map((v) => [v, `${v} %`]); }
  _dropdown(x, key, label, options) { const s = this._st(x, key); return s ? `<label class="field"><span>${label}</span><select data-e="${esc(s.entity_id)}" data-key="${esc(s.entity_id)}" ${gone(s) ? "disabled" : ""}>${options.map(([v, n]) => `<option value="${v}" ${v === s.state ? "selected" : ""}>${n}</option>`).join("")}</select></label>` : ""; }
  _timeField(x, key, label) { const s = this._st(x, key); return s ? `<label class="field"><span>${label}</span><input type="time" value="${esc(s.state.slice(0, 5))}" data-e="${esc(s.entity_id)}" data-key="${esc(s.entity_id)}" ${gone(s) ? "disabled" : ""}></label>` : ""; }

  _range01(x, key, label, name = "") {
    const s = this._st(x, key); if (!s) return "";
    const player = s.entity_id.startsWith("media_player."), v = player ? (s.attributes.volume_level ?? 0) * 100 : Number(s.state) || 0, step = player ? 100 / 12 : 5, min = player ? 0 : s.attributes.min ?? 0;
    return `<div class="ctl">${name ? `<div class="lab">${icon(name)}${label}</div>` : `<div class="lab">${label}</div>`}<div class="rng"><input type="range" min="${player || !min ? 0 : 5}" max="100" step="${player ? step.toFixed(4) : 5}" value="${v}" aria-label="${label}" data-e="${esc(s.entity_id)}" data-key="r-${esc(s.entity_id)}" ${gone(s) || (player && s.state === "off") ? "disabled" : ""}><output>${Math.round(v)} %</output></div></div>`;
  }
  /** Seconds into the chapter right now, counted on from the last report. */
  _pos(s) { const a = s.attributes, p = a.media_position; if (p == null) return null; const x = p + (s.state === "playing" ? Math.max(0, Date.now() - Date.parse(a.media_position_updated_at)) / 1000 : 0); return a.media_duration ? Math.min(a.media_duration, x) : x; }
  _tick() {
    for (const el of this._wrap.querySelectorAll("[data-pos]")) { const s = this._hass?.states[el.dataset.pos], p = s && this._pos(s); if (p == null) continue; el.querySelector("i").style.width = `${s.attributes.media_duration ? ((p / s.attributes.media_duration) * 100).toFixed(1) : 0}%`; el.nextElementSibling.firstElementChild.textContent = this._len(p); }
  }
  _player(b) {
    const t = this.t, s = this._st(b, "player"); if (!s) return "";
    if (gone(s)) return `<div class="player"><p class="sub">${t.noLive}</p></div>`;
    if (s.state === "off") return `<div class="player"><p class="sub">${t.asleep}. ${t.wakeSelf}</p></div>`;
    const a = s.attributes, f = b.figure, on = s.state === "playing" || s.state === "buffering", id = esc(s.entity_id), key = (act, ic, label, cls = "") => `<button class="sq ${cls}" data-act="media" data-v="${act}" data-e="${id}" data-key="${ic}-${id}" aria-label="${label}" ${f ? "" : "disabled"}>${icon(ic)}</button>`;
    const track = a.media_title && a.media_title !== f?.title ? a.media_title : "", n = f?.chapters.length;
    const sub = [track ? f?.title : f?.series, a.media_track && n ? `${a.media_track}/${n}` : ""].filter(Boolean).join(" · ");
    return `<div class="player"><div class="now"><span class="pic">${this._pic(f?.image, "figure")}</span><div><b>${esc(track || f?.title || t.noFigure)}</b><small>${esc(sub)}</small></div></div>
      ${f && a.media_duration ? `<span class="meter" data-pos="${id}" style="margin-top:12px"><i></i></span><div class="times"><span>0:00</span><span>${this._len(a.media_duration)}</span></div>` : ""}
      <div class="keys">${key("media_previous_track", "prev", t.prev)}${on ? key("media_pause", "pause", t.pause, "go") : key("media_play", "play", t.play, "go")}${key("media_next_track", "next", t.tapDir)}</div>${this._range01(b, "player", t.volumeNow, "volume")}</div>`;
  }
  _sleep(b) {
    const t = this.t, p = this._st(b, "player"), s = this._st(b, "sleep_timer"), at = gone(s) ? NaN : Date.parse(s.state), on = at > Date.now(); if (!p || gone(p) || p.state === "off") return "";
    const btn = (m, text) => `<button class="btn" data-act="timer" data-v="${m}" data-id="${esc(b.device)}" data-key="s${m}-${esc(b.id)}">${text}</button>`;
    return `<div class="ctl"><div class="lab">${icon("moon")}${t.timer}</div>${on ? `<p>${fill(s.attributes.alarm ? t.alarmAt : t.timerUntil, this._clock(at))}</p>` : ""}<div class="row-btn">${on ? btn(0, t.off) : [15, 30, 60].map((m) => btn(m, `${m} min`)).join("")}<button class="btn" data-act="press" data-e="${esc(this._st(b, "sleep")?.entity_id)}" data-key="z-${esc(b.id)}">${t.sleepNow}</button></div></div>`;
  }
  _drawBoxes(all) {
    const t = this.t, d = this._data, boxes = this._boxes(), parts = [];
    parts.push(["boxes", boxes.length ? `<div class="boxes">${boxes.map((b) => this._box(b)).join("")}</div>` : `<div class="msg"><b>${t.noBox}</b></div>`]);
    parts.push(["notes", this._notes(all ? null : boxes)]);
    if (all && d.creatives.length) parts.push(["creative", this._sec("creative", t.creative, `<div class="tiles">${d.creatives.map((c) => this._tile(c)).join("")}</div>`, { count: d.creatives.length })]);
    return parts;
  }
  _box(b) {
    const t = this.t, a = this._st(b, "awake"), known = !gone(a), awake = a?.state === "on", last = Date.parse(this._val(b, "last_awake")), min = Number(this._val(b, "awake_today")), open = this._open.has(b.id);
    const today = this._val(b, "awake_today") != null && min >= 1 ? fill(t.todayFor, this._min(min)) : "", power = this._val(b, "battery"), state = !(b.tracker || b.live) || !a ? t.noTracker : !known ? t.noTracker : [awake ? t.awake : t.asleep, today || (!awake && last ? fill(t.lastAwake, this._ago(last)) : ""), power != null ? `${fill(t.battery, `${power} %`)}${this._val(b, "charging") === "on" ? `, ${t.charging}` : ""}` : ""].filter(Boolean).join(" · ");
    const night = this._val(b, "schedule") === "on", nightText = night ? fill(t.nightOn, this._hhmm(this._val(b, "night_start") || "0:0"), this._hhmm(this._val(b, "day_start") || "0:0"), this._val(b, "night_volume")) : t.nightOff;
    const led = [["on", t.on], ["dimmed", t.dimmed], ["off", t.off]], ledS = [["unchanged", t.unchanged], ...led], ctl = (i, label, html) => (html ? `<div class="ctl"><div class="lab">${icon(i)}${label}</div>${html}</div>` : "");
    const shut = this._shut(`box-${b.id}`), brief = this._shut(`night-${b.id}`), from = this._hhmm(this._val(b, "night_start") || "0:0"), to = this._hhmm(this._val(b, "day_start") || "0:0");
    const ear = !night || b.live ? "" : b.pending ? `<div class="note ear">${icon("alert", "s-warn")}<div role="status"><b>${t.earNow}</b><span>${t.earNowText}</span></div></div>` : shut || brief ? "" : `<div class="note ear">${icon("info", "s-info")}<div><span>${fill(t.earHint, from, to)}</span></div></div>`;
    const top = `<div class="btop"><div class="bimg">${this._pic(b.image, "box")}</div><div class="bname"><h3>${esc(b.name)}</h3>${known ? `<button class="stat sub" data-act="info" data-e="${esc(a.entity_id)}" data-key="i-${esc(b.id)}"><span class="dot ${awake ? "on" : ""}"></span>${state}</button>` : `<p class="stat sub">${state}</p>`}</div>${this._chev(`box-${b.id}`, shut, b.name)}</div>`;
    if (shut) return `<article class="box shut">${top}${ear}</article>`;
    return `<article class="box">${top}
      ${b.live ? this._player(b) + this._sleep(b) + this._range01(b, "max_volume", t.volume, "volume") + this._range01(b, "max_headphone_volume", t.phones, "phones") : ctl("volume", t.volume, this._choice(b, "max_volume", this._vols())) + ctl("phones", t.phones, this._choice(b, "max_headphone_volume", this._vols()))}
      <div class="lines">${night ? `<div class="split">${this._toggle(b, "schedule", t.night, nightText)}${this._chev(`night-${b.id}`, brief, t.night)}</div>` : this._toggle(b, "schedule", t.night, nightText)}
      ${ear}${night && !brief ? `<div class="two">${this._timeField(b, "night_start", t.from)}${this._dropdown(b, "night_volume", t.nightVol, this._vols())}${this._timeField(b, "day_start", t.to)}${this._dropdown(b, "day_volume", t.dayVol, this._vols())}${open ? this._dropdown(b, "night_led", t.ledNight, ledS) + this._dropdown(b, "day_led", t.ledDay, ledS) : ""}</div>${open ? this._toggle(b, "schedule_headphones", t.alsoPhones) : ""}` : ""}
      ${open ? `${this._toggle(b, "tap_and_tilt", t.tap, t.tapSub)}${this._toggle(b, "skipping", t.skipping)}${this._toggle(b, "scrubbing", t.scrubbing)}${this._st(b, "tap_direction") ? `<div class="ctl" style="padding-bottom:16px;margin-top:0;padding-top:12px"><div class="lab">${t.tapDir}</div>${this._choice(b, "tap_direction", [["left", t.left], ["right", t.right]])}</div>` : ""}` : ""}</div>
      ${open && b.live ? `${this._range01(b, "light", t.light, "light")}<h4 style="margin-top:20px;font-size:14px">${t.bedtime}</h4>${this._range01(b, "bedtime_volume", t.volume)}${this._range01(b, "bedtime_headphone_volume", t.phones)}${this._range01(b, "bedtime_light", t.light)}${b.bedtimes.length ? `<h4 style="margin-top:20px;font-size:14px">${t.bedtimes}</h4><div class="lines" style="margin-top:6px">${b.bedtimes.map((x) => this._toggle(b, `bedtime_${x.id}`, esc(x.name), [x.sleep, x.wake].filter(Boolean).map((v) => this._hhmm(v)).join(" – "))).join("")}</div>` : ""}` : ""}
      ${open ? ctl("light", t.led, this._choice(b, "led", led)) : ""}<button class="link" data-act="more" data-v="${esc(b.id)}" data-key="m-${esc(b.id)}" aria-expanded="${open}">${open ? t.less : t.more}</button></article>`;
  }
  _notes(boxes) {
    const t = this.t, d = this._data, l = [], add = (cls, ic, a, b, more = "") => l.push(`<li><div class="note">${icon(ic, `s-${cls}`)}<div><b>${a}</b><span>${b}</span>${more}</div></div></li>`);
    if (!d.ok) add("bad", "alert", t.stale, t.staleText);
    for (const b of boxes || d.boxes) {
      if (b.pending && !b.live && this._val(b, "schedule") !== "on") add("warn", "sync", t.pending, fill(t.pendingText, esc(b.name)));
      const power = this._val(b, "battery"); if (power != null && power < 15 && this._val(b, "charging") !== "on") add("warn", "battery", t.lowBattery, `${esc(b.name)}: ${power} %`);
    }
    if (!boxes) {
      for (const c of d.creatives) {
        if (c.errors.length) add("bad", "alert", t.failedConv, `${esc(c.name)}: ${[...new Set(c.errors)].map((e) => t[e] && ["wrongFormat", "tooLong"].includes(e) ? t[e] : t.unknownError).join(", ")}`);
        else if (c.left != null && c.left < 300 && c.seconds > 0) add("info", "info", t.almost, `${esc(c.name)}: ${fill(t.freeMin, this._min(c.left / 60))}`);
        if (c.tune) add("info", "info", t.tuneOn, `${esc(c.name)}: ${esc(c.tune)}`);
      }
      d.messages.slice(0, 5).forEach((m, i, a) => add("info", "mail", esc(m.text), Number.isFinite(Date.parse(m.time)) ? this._ago(Date.parse(m.time)) : "", i === a.length - 1 ? `<br><button class="link" data-act="read" data-key="read">${t.readAll}</button>` : ""));
    }
    return l.length ? this._sec("notes", t.notes, `<ul class="notes">${l.join("")}</ul>`, { count: l.length }) : "";
  }
  _fill(c) { const all = (c.seconds || 0) + (c.left || 0) || 5400; return Math.min(100, ((c.seconds || 0) / all) * 100).toFixed(1); }
  _sum(c) { const t = this.t; return c.converting ? t.converting : c.chapters.length ? `${this._count(c.chapters.length)} · ${fill(t.freeMin, this._min((c.left || 0) / 60))}` : t.empty; }
  _tile(c) { return `<button class="tile" data-act="tonie" data-v="${esc(c.id)}" data-key="t-${esc(c.id)}"><span class="pic">${this._pic(c.image, "figure")}</span><span><b>${esc(c.name)}</b><small>${this._sum(c)}</small><span class="meter"><i style="width:${this._fill(c)}%"></i></span></span></button>`; }

  /* ---------- creative tonie ---------- */
  _drawTonie(c, back) {
    const t = this.t, dr = this._draft, busy = this._busy, mic = this._mic, canRec = Boolean(window.MediaRecorder && navigator.mediaDevices?.getUserMedia), full = c.left != null && c.left < 1;
    const parts = [["top", `${back ? `<button class="crumb" data-act="back" data-key="back">${icon("back")}${t.back}</button>` : ""}<div class="big"><div class="pic">${this._pic(c.image, "figure")}</div><div><h2>${esc(this._config.title && !back ? this._config.title : c.name)}</h2><p class="sub">${this._sum(c)}</p><span class="meter"><i style="width:${this._fill(c)}%"></i></span></div></div>`]];
    let add = "";
    if (busy) add = `<div class="panel" role="status"><b>${fill(busy.done >= 1 ? t.processing : t.uploading, esc(busy.name))}</b><span class="meter"><i style="width:${(busy.done * 100).toFixed(0)}%"></i></span></div>`;
    else if (mic?.on) add = `<div class="panel"><div class="rec"><span class="pulse"></span><span>${t.recording}</span></div><div class="rec" style="margin-top:8px"><b data-clock>0:00</b></div><div class="row-btn"><button class="btn main" data-act="stop" data-key="stop">${icon("stop")}${t.stop}</button></div></div>`;
    else if (mic?.blob) add = `<div class="panel"><label class="field"><span>${t.title}</span><input type="text" maxlength="128" data-key="recname" data-rec value="${esc(mic.name)}"></label><audio controls src="${mic.url}"></audio><div class="row-btn"><button class="btn main" data-act="sendrec" data-key="sendrec">${icon("upload")}${t.send}</button><button class="btn" data-act="discard" data-key="discard">${t.discard}</button></div></div>`;
    else if (!dr) add = `<div class="row-btn"><button class="btn main" data-act="file" data-key="file" ${full ? "disabled" : ""}>${icon("upload")}${t.addFile}</button>${canRec ? `<button class="btn" data-act="record" data-key="record" ${full ? "disabled" : ""}>${icon("mic")}${t.record}</button>` : ""}</div>`;
    parts.push(["add", add]);
    parts.push(["info", this._note ? `<ul class="notes" role="status" style="margin-top:14px"><li><div class="note">${icon(this._note.bad ? "alert" : "check", this._note.bad ? "s-bad" : "s-ok")}<div><span style="color:var(--ink)">${esc(this._note.text)}</span></div></div></li></ul>` : ""]);
    if (c.tune) parts.push(["tune", `<ul class="notes"><li><div class="note">${icon("info", "s-info")}<div><b>${t.tuneOn}</b><span>${esc(c.tune)}</span><br><button class="link" data-act="untune" data-v="${esc(c.id)}" data-key="untune">${t.removeTune}</button></div></div></li></ul>`]);
    if (c.chapters.length) {
      const by = new Map(c.chapters.map((x) => [x.id, x]));
      const list = dr ? dr.order.filter((id) => by.has(id)).map((id, i, all) => { const x = by.get(id), out = dr.remove.has(id), name = esc(dr.titles[id] ?? x.title); return `<li class="edit ${out ? "out" : ""}"><input type="text" maxlength="128" aria-label="${t.title} ${i + 1}" data-title="${esc(id)}" data-key="n-${esc(id)}" value="${name}" ${out ? "disabled" : ""}><button class="sq" data-act="up" data-v="${esc(id)}" data-key="u-${esc(id)}" aria-label="${fill(t.moveUp, name)}" ${i ? "" : "disabled"}>${icon("up")}</button><button class="sq" data-act="down" data-v="${esc(id)}" data-key="d-${esc(id)}" aria-label="${fill(t.moveDown, name)}" ${i < all.length - 1 ? "" : "disabled"}>${icon("down")}</button><button class="sq" data-act="drop" data-v="${esc(id)}" data-key="x-${esc(id)}" aria-label="${fill(out ? t.keep : t.del, name)}">${icon(out ? "undo" : "trash")}</button></li>`; })
        : c.chapters.map((x, i) => `<li><span class="no">${i + 1}</span><span class="tt">${esc(x.title)}</span><em>${x.converting ? icon("sync") : this._len(x.seconds)}</em></li>`);
      const tools = dr ? `<div class="row-btn"><button class="btn main" data-act="save" data-key="save" ${this._saving ? "disabled" : ""}>${t.save}</button><button class="btn" data-act="cancel" data-key="cancel">${t.cancel}</button></div>`
        : `<div class="row-btn"><button class="btn" data-act="svc" data-v="random" data-key="random" ${c.chapters.length < 2 ? "disabled" : ""}>${t.shuffle}</button><button class="btn" data-act="svc" data-v="title" data-key="title" ${c.chapters.length < 2 ? "disabled" : ""}>${t.sortAz}</button><button class="btn danger" data-act="clear" data-key="clear">${this._sure ? t.sure : t.clear}</button>${this._sure ? `<button class="btn" data-act="unsure" data-key="unsure">${t.cancel}</button>` : ""}</div>`;
      parts.push(["chapters", this._sec("chapters", this._count(c.chapters.length), `<ol class="list">${list.join("")}</ol>${tools}`, { byOption: false, open: Boolean(dr), side: dr ? "" : `<button class="link" data-act="edit" data-key="edit">${t.edit}</button>` })]);
    }
    if (!dr) parts.push(["opts", `<section><div class="lines" style="margin-top:0">${this._toggle(c, "live", t.live)}${this._toggle(c, "private", t.priv)}</div></section>`]);
    return parts;
  }

  /* ---------- collection ---------- */
  _found() {
    const q = this._query.trim().toLocaleLowerCase(this._lang), cmp = (a, b) => String(a || "").localeCompare(String(b || ""), this._lang, { numeric: true, sensitivity: "base" });
    const l = this._collection.filter((x) => !q || `${x.title} ${x.series || ""}`.toLocaleLowerCase(this._lang).includes(q)), title = (a, b) => cmp(a.title, b.title);
    return l.sort({ bySeries: (a, b) => (a.series ? 0 : 1) - (b.series ? 0 : 1) || cmp(a.series, b.series) || title(a, b), byTitle: title, byNew: (a, b) => (Date.parse(b.seen) || 0) - (Date.parse(a.seen) || 0) || title(a, b), byLong: (a, b) => b.seconds - a.seconds || title(a, b) }[this._sort]);
  }
  _isNew(x) { return x.seen && Date.now() - Date.parse(x.seen) < 14 * DAY; }
  _drawCollection() {
    const t = this.t, all = this._collection;
    if (!all.length) return [["none", `<div class="msg"><b>${this._data.households.some((h) => h.collection_ok) ? t.nothing : t.noColl}</b></div>`]];
    const l = this._found(), hours = all.reduce((s, x) => s + x.seconds, 0) / 3600, show = l.slice(0, this._limit);
    const shut = this.constructor.views.length === 1 && this._config.title !== "" && this._shut("figs");
    return [["sum", `<p class="sub" style="margin-top:4px">${fill(t.figures, this._n(all.length))}${hours >= 1 ? ` · ${this._n(hours)} h` : ""}</p>`],
      ["tools", shut ? "" : `<div class="tools"><input type="search" data-search placeholder="${t.search}" aria-label="${t.search}"><select data-sort aria-label="${t.sort}">${["bySeries", "byTitle", "byNew", "byLong"].map((k) => `<option value="${k}">${t[k]}</option>`).join("")}</select><button class="btn" data-act="random" data-key="rnd">${icon("dice")}${t.pickOne}</button></div>`],
      ["figs", shut ? "" : l.length ? `<div class="figs">${show.map((x) => `<button class="fig" data-act="figure" data-v="${esc(x.id)}" data-key="f-${esc(x.id)}">${this._isNew(x) ? `<span class="tag">${t.isNew}</span>` : ""}${x.locked ? icon("lock", "lk") : ""}<span class="pic">${this._pic(x.image, "figure")}</span><b>${esc(x.title)}</b>${x.series && x.series !== x.title ? `<small>${esc(x.series)}</small>` : ""}</button>`).join("")}</div>${l.length > show.length ? `<div class="row-btn"><button class="btn" data-act="all" data-key="all">${fill(t.showAll, this._n(l.length))}</button></div>` : ""}` : `<div class="msg"><b>${t.nothing}</b></div>`]];
  }
  _drawFigure(x) {
    const t = this.t, sub = [x.series !== x.title ? esc(x.series) : "", x.seconds ? this._min(x.seconds / 60) : "", esc(x.language)].filter(Boolean).join(" · ");
    return [["ftop", `<div class="sechead"><button class="crumb" data-act="back" data-key="back">${icon("back")}${t.back}</button><button class="btn" data-act="random" data-key="rnd">${icon("dice")}${t.pickOne}</button></div><div class="big"><div class="pic">${this._pic(x.image, "figure")}</div><div><h2>${esc(x.title)}</h2><p class="sub">${sub}</p>${x.seen ? `<p class="sub">${fill(t.newSince, this._date(Date.parse(x.seen), { day: "numeric", month: "long", year: "numeric" }))}</p>` : ""}</div></div>`],
      ["fopt", `<div class="lines">${this._hass.user?.is_admin === false ? "" : `<button class="tog" role="switch" data-act="lock" data-v="${esc(x.id)}" data-key="lock" aria-checked="${x.locked}"><span><b>${t.lockIt}</b><small>${t.lockSub}</small></span><span class="sw"></span></button>`}${x.tune ? `<div class="note" style="padding:12px 0">${icon("info", "s-info")}<div><b>${t.tuneOn}</b><span>${esc(x.tune)}</span><br><button class="link" data-act="untune" data-v="${esc(x.id)}" data-key="untune">${t.removeTune}</button></div></div>` : ""}</div>`],
      ["fchap", x.chapters.length ? this._sec("chapters", this._count(x.chapters.length), `<ol class="list">${x.chapters.map((c, i) => `<li><span class="no">${i + 1}</span><span class="tt">${esc(c.title)}</span><em>${c.seconds ? this._len(c.seconds) : ""}</em></li>`).join("")}</ol>`, { byOption: false }) : ""]];
  }

  /* ---------- analysis ---------- */
  _drawAnalysis() {
    const t = this.t, boxes = this._boxes(), b = boxes.find((x) => x.id === this._anBox) || boxes[0], parts = [];
    if (b) {
      if (boxes.length > 1) parts.push(["pick", `<div class="pick">${this._seg(t.box, boxes.map((x) => [x.id, esc(x.name)]), b.id, "anbox")}</div>`]);
      if (!b.tracker && !b.live) parts.push(["use", this._sec("usage", `${t.usage}: ${esc(b.name)}`, `<p class="hint">${t.trackerHint}</p><button class="link" data-act="options" data-key="options">${t.openOptions}</button>`)]);
      else parts.push(["use", this._usage(b)]);
    }
    const fav = this._favorites(); if (fav) parts.push(["fav", fav]);
    if (this._collection.length) parts.push(["coll", this._collectionFacts()]);
    return parts;
  }
  _load(b) {
    const id = b.live ? b.entities.played_today : b.entities.awake_today, n = this._range, key = `${id}|${n}`, slot = this._history.get(key);
    if (!id || (slot && (slot.busy || Date.now() - slot.at < 10 * 60e3))) return slot;
    const next = { ...slot, busy: true }; this._history.set(key, next);
    const days = lastDays(n * 2, this._zone), start = new Date(Date.parse(`${days[0]}T00:00:00Z`) - DAY);
    this._hass.callWS({ type: "recorder/statistics_during_period", start_time: start.toISOString(), statistic_ids: [id], period: "hour", types: ["change"], units: { duration: "min" } })
      .then((r) => { this._history.set(key, { at: Date.now(), rows: r[id] || [] }); }, () => { this._history.set(key, { at: Date.now(), rows: slot?.rows || [] }); }).finally(() => this._schedule());
    return next;
  }
  _usage(b) {
    const t = this.t, n = this._range, slot = this._load(b), sec = (body) => this._sec("usage", `${b.live ? t.playTime : t.usage}: ${esc(b.name)}`, body, { side: this._seg(t.range, [[7, t.d7], [30, t.d30], [365, t.d365]], n, "range") });
    if (!slot?.rows) return sec(`<p class="load">${t.loading}</p>`);
    const all = sumUsage(slot.rows, this._zone).days, keys = lastDays(n * 2, this._zone), old = keys.slice(0, n), now = keys.slice(n), today = now.at(-1), live = Number(this._val(b, b.live ? "played_today" : "awake_today") ?? NaN);
    if (Number.isFinite(live)) all.set(today, Math.max(live, all.get(today) || 0)); // statistics lag behind by up to an hour
    const first = [...all.keys()].sort()[0]; if (!first || !slot.rows.length) return sec(`<p class="load">${t.noHist}</p>`);
    const days = now.filter((k) => k >= first), vals = days.map((k) => all.get(k) || 0), sum = vals.reduce((a, x) => a + x, 0), avg = sum / days.length, best = Math.max(...vals), activeN = vals.filter((v) => v >= 5).length;
    const prev = first <= old[0] ? old.reduce((a, k) => a + (all.get(k) || 0), 0) / n : null, diff = prev >= 1 ? Math.round((avg / prev - 1) * 100) : null, fact = (a, x, c = "", cls = "") => `<div class="fact"><span>${a}</span><b class="${cls}">${x}</b><small>${c}</small></div>`;
    const facts = `<div class="facts">${fact(t.perDay, this._min(avg), diff == null ? "" : fill(t.before, `${diff > 0 ? "+" : diff < 0 ? "−" : "±"}${Math.abs(diff)} %`))}${fact(t.total, this._min(sum))}${fact(t.longest, this._min(best), best ? this._dayText(days[vals.indexOf(best)]) : "")}${fact(t.active, this._n(activeN), fill(t.ofDays, this._n(days.length)))}</div>`;
    // bars: days, or weeks for 12 months
    const size = n === 365 ? 7 : 1, start = now.length % size, bars = []; for (let i = start; i < now.length; i += size) { const g = now.slice(i, i + size); bars.push({ from: g[0], to: g.at(-1), v: g.reduce((a, k) => a + (all.get(k) || 0), 0) }); }
    const top = Math.max(30, ...bars.map((x) => x.v)), step = [10, 15, 30, 60, 120, 180, 240, 300, 600, 900, 1200, 1800, 3000, 6000].find((s) => top / s <= 4) || 12000, max = Math.ceil(top / step) * step, lines = Array.from({ length: max / step + 1 }, (_, i) => i * step);
    this._bars = bars; const every = n === 7 ? 1 : n === 30 ? 7 : 13;
    const chart = `<h4 style="margin-top:22px;font-size:13px">${t.course}</h4><div class="chart">${lines.map((v) => `<div class="gl" style="top:${(100 - (v / max) * 100).toFixed(2)}%"><span>${v % 60 || !v ? `${v} min` : `${v / 60} h`}</span></div>`).join("")}<div class="bars">${bars.map((x, i) => `<i data-bar="${i}" style="--v:${((x.v / max) * 100).toFixed(2)}%"></i>`).join("")}</div></div><div class="xs">${bars.map((x, i) => ((bars.length - 1 - i) % every ? "" : `<span style="${i === bars.length - 1 && n > 7 ? "right:0;transform:none" : `left:${(((i + 0.5) / bars.length) * 100).toFixed(2)}%`}">${this._dayText(x.from, n === 7 ? { weekday: "short" } : { day: "numeric", month: "short" })}</span>`)).join("")}</div><p class="read" data-read>&nbsp;</p>`;
    // heat map
    const from = Date.now() - n * DAY, { grid } = sumUsage(slot.rows.filter((r) => r.start >= from), this._zone), weeks = Array(7).fill(0); for (const k of days) weeks[(new Date(`${k}T12:00:00Z`).getUTCDay() + 6) % 7]++;
    const cell = grid.map((r, d) => r.map((v) => (weeks[d] ? v / weeks[d] : 0))), peak = Math.max(...cell.flat()), lim = [0.25, 0.5, 0.75].map((q) => q * peak), cls = (v) => (v < 0.5 ? "" : `h${lim.filter((x) => v > x).length}`), names = Array.from({ length: 7 }, (_, i) => this._dayText(`2024-01-0${i + 1}`, { weekday: "short" }));
    const heat = peak >= 1 ? this._sec("hours", t.hours, `<p class="sub">${t.hoursSub}</p><div class="heat" role="img" aria-label="${t.hours}">${cell.map((r, d) => `<span>${names[d]}</span>${r.map((v, h) => `<i class="${cls(v)}" title="${names[d]} ${h}–${h + 1}: ${Math.round(v)} min"></i>`).join("")}`).join("")}<span></span>${Array.from({ length: 24 }, (_, h) => `<span class="hr">${h % 6 ? "" : h}</span>`).join("")}</div><div class="legend">${[0, ...lim].map((v, i) => `<span><i style="background:var(--h${i})"></i>${i ? ">" : "≤"} ${this._n(i ? v : lim[0], peak < 8 ? 1 : 0)} min</span>`).join("")}</div>`) : "";
    return sec(`${facts}${chart}<p class="hint">${b.live ? t.liveHint : t.usageHint}</p>`) + heat;
  }
  _favorites() {
    const all = [...this._collection, ...this._data.creatives.map((c) => ({ ...c, title: c.name }))], top = Object.entries(this._data.played).map(([id, s]) => [all.find((x) => x.id === id), s]).filter(([x, s]) => x && s >= 60).sort((a, b) => b[1] - a[1]).slice(0, 6);
    return top.length ? this._sec("fav", this.t.favorites, `<div class="rank">${top.map(([x, s]) => `<div class="fav"><span class="pic">${this._pic(x.image, "figure")}</span><div><dt style="display:flex"><b>${esc(x.title)}</b><span>${this._min(s / 60)}</span></dt><span class="meter"><i style="width:${((s / top[0][1]) * 100).toFixed(1)}%"></i></span></div></div>`).join("")}</div>`) : "";
  }
  _collectionFacts() {
    const t = this.t, l = this._collection, secs = l.reduce((a, x) => a + x.seconds, 0), by = new Map(), long = [...l].sort((a, b) => b.seconds - a.seconds)[0], fresh = l.filter((x) => x.seen && Date.now() - Date.parse(x.seen) < 365 * DAY).length;
    for (const x of l) if (x.series) by.set(x.series, (by.get(x.series) || 0) + 1);
    const top = [...by].sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0])).slice(0, 6), max = top[0]?.[1] || 1, fact = (a, x, c = "", cls = "") => `<div class="fact"><span>${a}</span><b class="${cls}">${x}</b><small>${c}</small></div>`;
    return this._sec("coll", t.collection, `<div class="facts">${fact("Tonies", this._n(l.length))}${secs ? fact(t.playTime, `${this._n(secs / 3600)} h`) + fact(t.longestTonie, esc(long.title), this._min(long.seconds / 60), "txt") : ""}${fact(t.since, this._n(fresh))}</div>`) + (top.length ? this._sec("series", t.series, `<dl class="rank">${top.map(([n, c]) => `<div><dt><b>${esc(n)}</b><span>${this._n(c)}</span></dt><dd><span class="meter"><i style="width:${((c / max) * 100).toFixed(1)}%"></i></span></dd></div>`).join("")}</dl>`) : "");
  }
  _hover(e) {
    const el = e.target.closest?.("[data-bar]"); if (!el) return; const x = this._bars?.[el.dataset.bar], r = this._wrap.querySelector("[data-read]"); if (!x || !r) return;
    this._wrap.querySelectorAll(".bars .sel").forEach((i) => i.classList.remove("sel")); el.classList.add("sel");
    r.innerHTML = `<b>${this._dayText(x.from, { weekday: x.from === x.to ? "short" : undefined, day: "numeric", month: "short" })}${x.to !== x.from ? ` – ${this._dayText(x.to)}` : ""}</b> · ${this._min(x.v)}`;
  }

  /* ---------- actions ---------- */
  async _call(name, data) { try { await this._hass.callService(DOMAIN, name, data); return true; } catch { this._schedule(); return false; } } // Home Assistant shows the reason itself
  _setEntity(id, value) {
    const domain = id.split(".")[0], s = this._hass.states[id];
    const [service, data] = domain === "switch" ? [s.state === "on" ? "turn_off" : "turn_on", {}] : domain === "time" ? ["set_value", { time: `${value}:00` }] : domain === "number" ? ["set_value", { value: Number(value) }] : domain === "media_player" ? ["volume_set", { volume_level: Number(value) / 100 }] : ["select_option", { option: value }];
    this._hass.callService(domain, service, { entity_id: id, ...data }).catch(() => { for (const slot of this._slots.values()) slot.html = null; this._schedule(); });
  }
  _go(key) { this._draw(); if (this.getBoundingClientRect().top < 0) this.scrollIntoView({ block: "start" }); this._wrap.querySelector(`[data-key="${CSS.escape(key)}"]`)?.focus({ preventScroll: true }); }
  _reset() { this._draft = null; this._note = null; this._sure = false; if (!this._busy) this._stopMic(); }
  async _click(e) {
    const el = e.target.closest?.("button[data-act]"); if (!el || el.disabled) return;
    const { act, v, e: id } = el.dataset, c = this._data && this._creative(), d = this._draft;
    if (act !== "clear" && act !== "unsure" && this._sure) { this._sure = false; this._schedule(); }
    switch (act) {
      case "view": this._view = v; this._figure = this._tonie = null; this._reset(); return this._draw();
      case "toggle": case "select": return this._setEntity(id, v);
      case "media": return this._hass.callService("media_player", v, { entity_id: id }).catch(() => {});
      case "press": return this._hass.callService("button", "press", { entity_id: id }).catch(() => {});
      case "timer": return this._call("sleep_timer", { device_id: el.dataset.id, minutes: Number(v) });
      case "info": return this.dispatchEvent(new CustomEvent("hass-more-info", { bubbles: true, composed: true, detail: { entityId: id } }));
      case "fold": return this._fold(v);
      case "more": this._open.has(v) ? this._open.delete(v) : this._open.add(v); return this._draw();
      case "read": return this._call("read_messages", {});
      case "tonie": this._reset(); this._tonie = v; return this._go("back");
      case "back": { const key = this._tonie ? `t-${this._tonie}` : `f-${this._figure}`; this._tonie = this._figure = null; this._reset(); return this._go(key); }
      case "file": this._note = null; return this._file.click();
      case "record": return this._record();
      case "stop": return this._mic?.rec.stop();
      case "discard": this._stopMic(); return this._draw();
      case "sendrec": { const { blob, name } = this._mic; if (await this._uploadAll([[blob, name]])) { this._stopMic(); this._draw(); } return; }
      case "edit": this._note = null; this._draft = { order: c.chapters.map((x) => x.id), titles: {}, remove: new Set() }; return this._draw();
      case "cancel": this._draft = null; return this._draw();
      case "up": case "down": d.order = shift(d.order, v, act === "up" ? -1 : 1); return this._draw();
      case "drop": d.remove.has(v) ? d.remove.delete(v) : d.remove.add(v); return this._draw();
      case "save": { this._saving = true; this._draw(); const titles = Object.fromEntries(Object.entries(d.titles).filter(([k, x]) => x.trim() && x !== c.chapters.find((y) => y.id === k)?.title)); const ok = await this._call("edit_chapters", { device_id: c.device, order: d.order, titles, remove: [...d.remove] }); this._saving = false; if (ok) this._draft = null; return this._draw(); }
      case "svc": return this._call("sort_chapters", { device_id: c.device, order: v });
      case "clear": if (!this._sure) { this._sure = true; return this._draw(); } this._sure = false; this._draw(); return this._call("clear", { device_id: c.device });
      case "unsure": this._sure = false; return this._draw();
      case "figure": this._figure = v; return this._go("back");
      case "random": { const l = (this._query ? this._found() : this._collection).filter((x) => x.id !== this._figure); if (l.length) this._figure = l[Math.floor(Math.random() * l.length)].id; return this._go("rnd"); }
      case "all": this._limit = Infinity; return this._draw();
      case "lock": return this._call("set_lock", { tonie_id: v, locked: el.getAttribute("aria-checked") !== "true" });
      case "untune": return this._call("remove_tune", { tonie_id: v });
      case "anbox": this._anBox = v; return this._draw();
      case "range": this._range = Number(v); return this._draw();
      case "options": history.pushState(null, "", `/config/integrations/integration/${DOMAIN}`); return window.dispatchEvent(new CustomEvent("location-changed", { detail: { replace: false } }));
    }
  }
  _change(e) {
    const el = e.target; if (el.dataset.sort !== undefined) { this._sort = el.value; return this._draw(); }
    if (el.type === "range") this._held = 0;
    if (el.dataset.e && el.value) this._setEntity(el.dataset.e, el.value);
  }
  _input(e) {
    const el = e.target; if (el.type === "range") { this._held = Date.now(); const o = el.parentElement.querySelector("output"); if (o) o.textContent = `${Math.round(el.value)} %`; } else if (el.dataset.search !== undefined) { this._query = el.value; this._limit = 60; this._draw(); }
    else if (el.dataset.title) this._draft.titles[el.dataset.title] = el.value;
    else if (el.dataset.rec !== undefined) this._mic.name = el.value;
  }

  /* ---------- upload and recording ---------- */
  async _uploadAll(files) {
    const c = this._creative(); if (!c || !files.length || this._busy) return false; let ok = true; this._note = null;
    for (const [file, name] of files) {
      this._busy = { name, done: 0 }; this._draw();
      try { await this._send(c.id, file, name, (p) => { this._busy.done = p; this._draw(); }); } catch (code) {
        const say = await this._hass.loadBackendTranslation?.("exceptions", DOMAIN).catch(() => null), key = `component.${DOMAIN}.exceptions.${code}.message`, text = typeof code === "string" && !["cloud_error", "download"].includes(code) ? say?.(key) : "";
        this._note = { bad: true, text: `${this.t.uploadErr}: ${name}${text && text !== key ? `. ${text}` : ""}` }; ok = false; break;
      }
    }
    this._busy = null; if (ok) this._note = { text: this.t.uploaded }; this._draw(); return ok;
  }
  /** fetch() cannot report progress, so this uses XMLHttpRequest with the login of the page. */
  async _send(id, file, title, progress) {
    const auth = this._hass.auth; if (auth.expired) await auth.refreshAccessToken();
    const type = (file.type || "").split(";")[0], ext = { "audio/mp4": "m4a", "audio/ogg": "ogg", "audio/webm": "webm" }[type] || "bin", form = new FormData();
    form.append("title", title); form.append("file", file, file.name || `recording.${ext}`);
    return new Promise((done, fail) => {
      const x = new XMLHttpRequest(); x.open("POST", this._hass.hassUrl(`/api/${DOMAIN}/upload/${encodeURIComponent(id)}`)); x.setRequestHeader("Authorization", `Bearer ${auth.accessToken ?? auth.data.access_token}`);
      x.upload.onprogress = (e) => { if (e.lengthComputable) progress(e.loaded / e.total); };
      x.onload = () => { if (x.status === 200) return done(); let code = ""; try { code = JSON.parse(x.responseText).message; } catch { /* no details */ } fail(x.status === 413 ? "too_large" : code); }; x.onerror = () => fail(""); x.send(form);
    });
  }
  async _record() {
    this._note = null; let stream;
    try { stream = await navigator.mediaDevices.getUserMedia({ audio: true }); } catch { this._note = { bad: true, text: this.t.micErr }; return this._draw(); }
    const type = ["audio/mp4", "audio/ogg;codecs=opus", "audio/webm;codecs=opus"].find((x) => MediaRecorder.isTypeSupported(x)), rec = new MediaRecorder(stream, type ? { mimeType: type } : {}), data = [], start = Date.now(), mic = this._mic = { on: true, rec, stream };
    rec.ondataavailable = (e) => { if (e.data.size) data.push(e.data); };
    rec.onstop = () => { clearInterval(mic.tick); stream.getTracks().forEach((x) => x.stop()); if (this._mic !== mic) return; const blob = new Blob(data, { type: rec.mimeType }); Object.assign(mic, { on: false, blob, url: URL.createObjectURL(blob), name: fill(this.t.recName, this._date(start, { day: "numeric", month: "long" })) }); this._draw(); };
    mic.tick = setInterval(() => { const el = this._wrap.querySelector("[data-clock]"); if (el) el.textContent = this._len((Date.now() - start) / 1000); }, 250);
    rec.start(1000); this._draw();
  }
  _stopMic() { const m = this._mic; this._mic = null; if (!m) return; clearInterval(m.tick); if (m.rec.state !== "inactive") m.rec.stop(); m.stream.getTracks().forEach((x) => x.stop()); if (m.url) URL.revokeObjectURL(m.url); }
}
class ToniesBoxCard extends ToniesCard { static views = ["box"]; }
class ToniesCreativeCard extends ToniesCard { static views = ["tonie"]; }
class ToniesCollectionCard extends ToniesCard { static views = ["collection"]; }

const CARDS = [
  ["tonies-cloud-card", ToniesCard, "Tonies", "Boxen, Kreativ-Tonies, Sammlung und Analyse / Boxes, Creative Tonies, collection and analysis"],
  ["tonies-box-card", ToniesBoxCard, "Tonies: Toniebox", "Lautstärke, Nachtruhe und LED einer Box / Volume, night mode and LED of a box"],
  ["tonies-creative-card", ToniesCreativeCard, "Tonies: Kreativ-Tonie", "Hochladen, aufnehmen und sortieren / Upload, record and sort"],
  ["tonies-collection-card", ToniesCollectionCard, "Tonies: Sammlung", "Alle Tonies mit Suche / All Tonies with search"],
];
if (globalThis.customElements && !customElements.get(CARDS[0][0])) {
  window.customCards = window.customCards || [];
  for (const [type, cls, name, description] of CARDS) { customElements.define(type, cls); window.customCards.push({ type, name, description, preview: true, documentationURL: "https://github.com/M-Rapske/ha-tonies-cloud" }); }
  console.info(`%c tonies-cloud-cards ${VERSION}`, "font-weight:bold");
}
