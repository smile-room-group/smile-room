/* 言葉の途中で改行しないようにする。文節の切れ目にだけ、目に見えない「改行してよい印」を入れる。
   <head> で読み込み、画面に出る前に処理する（後から動かない）。使えないブラウザでは何もしない。
   おかしな改行を見つけたら、JOIN（切らない言葉）か SPLIT（切ってよい所）に足す。 */
(function () {
  if (!window.Intl || !Intl.Segmenter) return;
  var ZW = '\u200B', WJ = '\u2060';
  var JOIN = /スマイルーム|がんセンター|月ごとに|手すり付き|ナースコール|シャワーチェア|コンビニエンスストア|ちらし寿司|お召し上がり|追い出|住み続け|住み替え|慣れ親しん|暮らし方|暮らし続け|お食事|お体|おゆみ野|ちはら台東?|誉田町|お問い合わせ|問い合わせ|お申し込み|父の日|母の日|敬老の日|ある日|よい日|お一人おひとり|[0-9０-９][0-9０-９,，.．:：]*\s*[^\s0-9、。]?/g;
  var SPLIT = /千葉県(?=千葉市|市原市)|千葉市(?=緑区)|市原市(?=ちはら台)|緑区(?=誉田町)|八丁目(?=19)/g;
  // 狭い箱に入る短い項目名だけで使う切れ目（文章の中では切らない）
  var SPLIT_SHORT = /月額費用(?=目安)|スマイルーム(?=おゆみ野|ちはら台)|高齢者向け(?=住宅)|提供(?=のみ)|介護用(?=ベッド)|トイレ(?=完備)|手すり(?=完備|付き)|ナース(?=コール)|シャワー(?=チェア)|24時間(?=スタッフ|見守り)|緊急(?=通報)|共用(?=ラウンジ)|車椅子対応(?=浴室)|玄関(?=オートロック)|コンビニエンス(?=ストア)|千葉県(?=がんセンター)|あたたかい(?=朝ごはん)/g;
  var AUX = /^(いう|いっ|つい|よる|よっ|とっ|おい|なる|なり|なっ|なら|なく|する|した|して|しま|しな|ある|あり|ない|いる|いま|いた|くだ|ござ|でき|ほど|だけ|まで|から|など|ので|のに|では|には|とは|こと|もの|とき|ため|よう|ところ|さま|さん|たち|ながら|やす|です|ます|ませ|まし)/;
  var PART = /^(は|が|を|に|で|と|も|の|へ|や|から|まで|より|では|には|とは|ても|でも|ので|て)$/;
  var VERB = /[一-龠々][きしりちみけえせれっ]$|(問い|追い|合い|会い|使い|向い|払い|扱い)$/;
  var HIRA = /^[ぁ-ゖー]/, HIRA_END = /[ぁ-ゖ]$/, OPEN = /[「『（(【〔\[]$/, PUNCT_END = /[、。！？!?・／」』）)】〕]$/, HEAD = /^[一-龠々ァ-ヶA-Za-zＡ-Ｚ0-9０-９]/;
  var seg = new Intl.Segmenter('ja', { granularity: 'word' });

  function mark(t) {
    t = t.replace(/[\u200B\u2060]/g, '');
    if (!/[ぁ-ヶ一-龠]/.test(t)) return t;
    var no = {}, yes = {}, m, i;
    JOIN.lastIndex = SPLIT.lastIndex = 0;
    while ((m = JOIN.exec(t))) for (i = 1; i < m[0].length; i++) no[m.index + i] = 1;
    while ((m = SPLIT.exec(t))) yes[m.index + m[0].length] = 1;
    if (t.trim().length <= 16) { SPLIT_SHORT.lastIndex = 0; while ((m = SPLIT_SHORT.exec(t))) yes[m.index + m[0].length] = 1; }
    var a = Array.from(seg.segment(t)), out = '';
    for (i = 0; i < a.length; i++) {
      var s = a[i].segment, at = a[i].index, p = i ? a[i - 1].segment : '', n = a[i + 1] ? a[i + 1].segment : '';
      var cut = false;
      if (p && !/\s$/.test(p) && !/^\s/.test(s) && !OPEN.test(p)) {
        if (/^[「『（(【]/.test(s)) cut = true;
        else if (PUNCT_END.test(p)) cut = HEAD.test(s) || HIRA.test(s) && !PART.test(s) && !AUX.test(s);
        else if (/^[おご]$/.test(p)) cut = false;
        else if (HEAD.test(s)) cut = HIRA_END.test(p) && !VERB.test(p) && !(/^[一-龠]$/.test(s) && /[のるたな]$/.test(p));
        else if (/^[おご]/.test(s) && (s.length > 1 ? HEAD.test(s[1]) || s.length > 2 : HEAD.test(n))) cut = HIRA_END.test(p);
        else if (HIRA.test(s)) cut = PART.test(p) && s.length > 2 && !AUX.test(s);
      }
      if (yes[at] || cut && !no[at]) out += ZW;
      for (var k = 0; k < s.length; k++) out += (k && yes[at + k] ? ZW : '') + s[k];
    }
    return out.replace(/町\d+-\d+-\d+/g, function (x) { return x.replace(/-/g, '-' + WJ); })
      .replace(/\u200B(?=[・㎡])/g, '').replace(/(\d)(?=㎡)/g, '$1' + WJ)
      .replace(/([〜」』）])\u200B?(?=[ぁ-ゖ0-9・])/g, '$1' + WJ);
  }
  function walk(root) {
    var w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT), n = root.nodeType === 3 ? root : w.nextNode();
    for (; n; n = w.nextNode()) {
      if (!n.data.trim() || !n.parentElement || n.parentElement.closest('head,script,style,textarea,select,noscript,svg')) continue;
      var v = mark(n.data);
      if (v !== n.data) n.data = v;
    }
  }
  document.documentElement.classList.add('phrase');
  new MutationObserver(function (list) {
    list.forEach(function (r) { r.addedNodes.forEach(function (n) { if (n.nodeType === 1 || n.nodeType === 3) walk(n); }); });
  }).observe(document.documentElement, { childList: true, subtree: true });
  /* コピーした文字には、印を残さない */
  document.addEventListener('copy', function (e) {
    var t = String(getSelection()), c = t.replace(/[\u200B\u2060]/g, '');
    if (t === c || !e.clipboardData) return;
    e.clipboardData.setData('text/plain', c); e.preventDefault();
  });
  document.addEventListener('DOMContentLoaded', function () { walk(document.body); });
})();
