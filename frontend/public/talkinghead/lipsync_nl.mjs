/**
* @class Nederlandse lipsync voor TalkingHead
*
* Zet Nederlandse woorden om naar Oculus visemes (mondvormen) met spellingsregels.
* De regelmotor (de manier waarop regels worden gelezen en toegepast) komt uit de
* Duitse en Engelse modules van TalkingHead (MIT licentie, github.com/met4citizen/TalkingHead).
* De regels, duren en getallen hieronder zijn voor het Nederlands geschreven.
*
* Visemes die TalkingHead kent:
*   PP  p b m (lippen dicht)          FF  f v w (onderlip tegen tanden)
*   DD  t d                            kk  k g ch (achter in de keel)
*   CH  tj sj (zoals "tjalk", "sjaal") SS  s z
*   nn  n l                            RR  r
*   TH  (Engelse th, zelden nodig)     sil stilte
*   aa  a aa                           E   e ee ei ij
*   I   i ie j                         O   o oo eu
*   U   oe uu (ronde lippen)
*
* Een regel ziet er zo uit: "links[LETTERS]rechts=visemes".
* Spatie betekent woordgrens, # betekent één of meer klinkers, ^ een medeklinker.
* Per letter wordt de eerste regel gebruikt die past, dus langere regels staan bovenaan.
*/

class LipsyncNl {

  constructor() {

    this.rules = {
      'A': [
        "[AAI]=aa I", "[AU]=aa U", "[AA]=aa", "[A]=aa"
      ],

      'B': [
        "[B]=PP"
      ],

      'C': [
        "[CH]=kk", "[CK]=kk", "[C]+=SS", "[C]=kk"
      ],

      'D': [
        " [DE] =DD E", " [DIT] =DD I DD", " [DAT] =DD aa DD", " [DIE] =DD I",
        "[DT]=DD", "[D]=DD"
      ],

      'E': [
        " [EEN] =E nn", " [EN] =E nn",
        "[EEUW]=E U", "[EAU]=O", "[EI]=E I", "[EE]=E", "[EU]=O",
        "[EN] =E",                   // -en aan het eind: de n hoor je meestal niet
        "[E]=E"
      ],

      'É': ["[É]=E"], 'È': ["[È]=E"], 'Ë': ["[Ë]=E"], 'Ê': ["[Ê]=E"],

      'F': [
        "[F]=FF"
      ],

      'G': [
        "[G]=kk"
      ],

      'H': [
        " [HET] =E DD",             // het klinkt als ut
        "[H]="                      // h: alleen adem, geen aparte mondvorm
      ],

      'I': [
        " [IK] =I kk", "[IEUW]=I U", "[ISCH] =I SS", "[IE]=I", "[IJ]=E I", "[I]=I"
      ],

      'Ï': ["[Ï]=I"],

      'J': [
        "[J]=I"
      ],

      'K': [
        "[K]=kk"
      ],

      'L': [
        "[L]=nn"
      ],

      'M': [
        "[M]=PP"
      ],

      'N': [
        " [NIET] =nn I DD", "[NG]=nn", "[NK]=nn kk", "[N]=nn"
      ],

      'O': [
        "[OOI]=O I", "[OEI]=U I", "[OE]=U", "[OO]=O", "[OU]=aa U", "[O]=O"
      ],

      'Ö': ["[Ö]=O"],

      'P': [
        "[PH]=FF", "[P]=PP"
      ],

      'Q': [
        "[QU]=kk FF", "[Q]=kk"
      ],

      'R': [
        "[R]=RR"
      ],

      'S': [
        "[SCH]=SS kk",              // sch = s + ch
        "[SJ]=CH", "[S]=SS"
      ],

      'T': [
        "[TJ]=CH", "[TH]=DD", "[T]=DD"
      ],

      'U': [
        "[UI]=O I", "[UU]=U", "[UW]=U", "[U]=O"   // korte u (bus, dus) is half open en rond
      ],

      'Ü': ["[Ü]=U"],

      'V': [
        " [VAN] =FF aa nn", "[V]=FF"
      ],

      'W': [
        "[W]=FF"                    // Nederlandse w: onderlip tegen de tanden
      ],

      'X': [
        "[X]=kk SS"
      ],

      'Y': [
        "[Y]=I"
      ],

      'Z': [
        "[Z]=SS"
      ]
    };

    const ops = {
      '#': '[AEIOUYÉÈËÊÏÖÜ]+',        // één of meer klinkers
      '.': '[BDVGJLMNRWZ]',           // stemhebbende medeklinker
      '^': '[BCDFGHJKLMNPQRSTVWXZ]',  // medeklinker
      '+': '[EIYÉÈËÊÏ]',              // e, i of y (c klinkt dan als s)
      ':': '[BCDFGHJKLMNPQRSTVWXZ]*', // nul of meer medeklinkers
      ' ': '\\b'                      // woordgrens
    };

    // Regels omzetten naar reguliere expressies
    Object.keys(this.rules).forEach( key => {
      this.rules[key] = this.rules[key].map( rule => {
        const posL = rule.indexOf('[');
        const posR = rule.indexOf(']');
        const posE = rule.indexOf('=');
        const strLeft = rule.substring(0, posL);
        const strLetters = rule.substring(posL + 1, posR);
        const strRight = rule.substring(posR + 1, posE);
        const strVisemes = rule.substring(posE + 1);

        const o = { regex: '', move: 0, visemes: [] };

        let exp = '';
        exp += [...strLeft].map( x => ops[x] || x ).join('');
        const ctxLetters = [...strLetters];
        ctxLetters[0] = ctxLetters[0].toLowerCase();
        exp += ctxLetters.join('');
        o.move = ctxLetters.length;
        exp += [...strRight].map( x => ops[x] || x ).join('');
        o.regex = new RegExp(exp);

        if ( strVisemes.length ) {
          strVisemes.split(' ').forEach( viseme => o.visemes.push(viseme) );
        }
        return o;
      });
    });

    // Hoe lang elke mondvorm ongeveer duurt (1 = gemiddeld)
    this.visemeDurations = {
      'aa': 1.0, 'E': 0.9, 'I': 0.9, 'O': 1.0, 'U': 1.0,
      'PP': 1.1, 'SS': 1.2, 'TH': 1.0, 'DD': 1.0, 'FF': 1.0,
      'kk': 1.2, 'nn': 0.85, 'RR': 0.9, 'CH': 1.1, 'sil': 1
    };

    // Pauzes (1 = gemiddeld)
    this.specialDurations = { ' ': 1, ',': 3, '-': 0.5, "'": 0.5, '.': 4, '!': 3, '?': 3 };

    // Getallen
    this.digits = ['nul', 'een', 'twee', 'drie', 'vier', 'vijf', 'zes', 'zeven', 'acht', 'negen'];
    this.ones = ['', 'een', 'twee', 'drie', 'vier', 'vijf', 'zes', 'zeven', 'acht', 'negen'];
    this.teens = ['tien', 'elf', 'twaalf', 'dertien', 'veertien', 'vijftien', 'zestien', 'zeventien', 'achttien', 'negentien'];
    this.tens = ['', '', 'twintig', 'dertig', 'veertig', 'vijftig', 'zestig', 'zeventig', 'tachtig', 'negentig'];

    // Tekens die je uitspreekt
    this.symbols = {
      '%': 'procent', '€': 'euro', '&': 'en', '+': 'plus', '$': 'dollar',
      '=': 'is', '@': 'at', '#': 'hekje'
    };
    this.symbolsReg = /[%€&\+\$=@#]/g;
  }

  tientallen(n) {
    if (n < 10) return this.ones[n];
    if (n < 20) return this.teens[n - 10];
    const t = Math.floor(n / 10), e = n % 10;
    return e ? this.ones[e] + 'en' + this.tens[t] : this.tens[t];  // vierentwintig
  }

  honderdtallen(n) {
    if (n < 100) return this.tientallen(n);
    const h = Math.floor(n / 100), rest = n % 100;
    return (h === 1 ? '' : this.ones[h]) + 'honderd' + (rest ? this.tientallen(rest) : '');
  }

  duizendtallen(n) {
    if (n < 1000) return this.honderdtallen(n);
    const d = Math.floor(n / 1000), rest = n % 1000;
    return (d === 1 ? '' : this.honderdtallen(d)) + 'duizend' + (rest ? ' ' + this.honderdtallen(rest) : '');
  }

  getalNaarWoorden(s) {
    const n = Number(s);
    if (s.length > 1 && s.startsWith('0')) {
      return [...s].map( c => this.digits[Number(c)] ).join(' ');  // bijvoorbeeld 06 nummers
    }
    if (n >= 1100 && n < 2000) {
      // jaartallen: 1984 = negentienhonderd vierentachtig
      const rest = n % 100;
      return this.tientallen(Math.floor(n / 100)) + 'honderd' + (rest ? ' ' + this.tientallen(rest) : '');
    }
    if (n >= 1000000) {
      const m = Math.floor(n / 1000000), rest = n % 1000000;
      return this.duizendtallen(m) + ' miljoen' + (rest ? ' ' + this.duizendtallen(rest) : '');
    }
    return n === 0 ? 'nul' : this.duizendtallen(n);
  }

  /**
  * Tekst klaarmaken: tekens en getallen uitschrijven, onnodige tekens weghalen.
  */
  preProcessText(s) {
    return s
      .replace(/[_*\":;()\[\]]/g, '')
      .replace(this.symbolsReg, (x) => ' ' + this.symbols[x] + ' ')
      .replace(/(\d)[.,](\d)/g, '$1 komma $2')
      .replace(/\d+/g, (x) => this.getalNaarWoorden(x))
      .replace(/(\D)\1\1+/g, '$1$1')
      .replace(/\s+/g, ' ')
      .toLowerCase()
      .trim();
  }

  /**
  * Nederlandse tekst omzetten naar visemes met tijden en duren.
  */
  wordsToVisemes(w) {
    const o = { words: w.toUpperCase(), visemes: [], times: [], durations: [], i: 0 };
    let t = 0;
    const chars = [...o.words];

    while (o.i < chars.length) {
      const c = chars[o.i];
      const ruleset = this.rules[c];
      let matched = false;

      if (ruleset) {
        const test = chars.slice(0, o.i).join('') + c.toLowerCase() + chars.slice(o.i + 1).join('');
        for (const rule of ruleset) {
          if (test.match(rule.regex)) {
            rule.visemes.forEach( viseme => {
              if (o.visemes.length && o.visemes[o.visemes.length - 1] === viseme) {
                // Zelfde mondvorm achter elkaar: langer vasthouden
                const d = 0.7 * (this.visemeDurations[viseme] || 1);
                o.durations[o.durations.length - 1] += d;
                t += d;
              } else {
                const d = this.visemeDurations[viseme] || 1;
                o.visemes.push(viseme);
                o.times.push(t);
                o.durations.push(d);
                t += d;
              }
            });
            o.i += rule.move;
            matched = true;
            break;
          }
        }
      }

      if (!matched) {
        o.i++;
        t += this.specialDurations[c] || 0;
      }
    }

    return o;
  }
}

export { LipsyncNl };
