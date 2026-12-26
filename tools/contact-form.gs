/**
 * KICK-TEE LAB お問い合わせフォームの受け取り役（Google Apps Script）
 *
 * サイトの contact.html / en/contact.html から送られた内容を、
 *   1. このスクリプトが付いているスプレッドシートに1行ずつ記録し、
 *   2. スクリプトを公開した Google アカウントにメールで知らせ、
 *   3. 送った人に受け付けの自動返信を送る。
 *
 * 置き場所：KICK-TEE LAB の Google アカウントで作ったスプレッドシート
 *           →「拡張機能」→「Apps Script」
 * 公開設定：実行ユーザー＝自分 ／ アクセスできるユーザー＝全員
 * 通知先は公開したアカウント自身なので、メールアドレスをここに書く必要はない。
 */
const SHEET_NAME = 'お問い合わせ';
const HEADER = ['受付日時', 'お名前', '組織名', 'メールアドレス', 'ご相談の種類', 'ご相談内容', '言語'];
const LIMIT = { name: 100, org: 200, email: 254, type: 100, message: 5000 };
const KEEP_QUOTA = 20; // 自動返信を止めてでも、自分への通知用に残しておく通数

/** 最初に一度だけ手で実行する。権限の許可と、テスト通知の送信を行う。 */
function setup() {
  getSheet_();
  MailApp.sendEmail({
    to: Session.getEffectiveUser().getEmail(),
    subject: '【KICK-TEE LAB】お問い合わせ通知のテスト',
    body: 'このメールが届いていれば、お問い合わせの通知はこのアカウントに届きます。',
    name: 'KICK-TEE LAB',
  });
}

function doGet() {
  return json_({ ok: true, service: 'KICK-TEE LAB contact' });
}

function doPost(e) {
  try {
    const p = (e && e.parameter) || {};
    // 人には見えない欄が埋まっていたら自動送信とみなし、記録せずに終える
    if (p.website) return json_({ ok: true });

    const d = {};
    Object.keys(LIMIT).forEach(function (k) {
      d[k] = String(p[k] || '').trim().slice(0, LIMIT[k]);
    });
    d.name = oneLine_(d.name);
    d.org = oneLine_(d.org);
    d.type = oneLine_(d.type);
    d.lang = p.lang === 'en' ? 'en' : 'ja';
    if (!d.name || !d.message || !isEmail_(d.email)) return json_({ ok: false, error: 'invalid' });

    save_(d);
    // ここから先で失敗しても、内容は記録済みなので受け付けは成功とする
    try { notify_(d); } catch (err) { console.error('通知の送信に失敗', err); }
    try { reply_(d); } catch (err) { console.error('自動返信の送信に失敗', err); }
    return json_({ ok: true });
  } catch (err) {
    console.error('受け付けに失敗', err);
    return json_({ ok: false, error: 'server' });
  }
}

function getSheet_() {
  const book = SpreadsheetApp.getActiveSpreadsheet();
  let sheet = book.getSheetByName(SHEET_NAME);
  if (!sheet) {
    sheet = book.insertSheet(SHEET_NAME);
    sheet.appendRow(HEADER);
    sheet.setFrozenRows(1);
  }
  return sheet;
}

function save_(d) {
  const lock = LockService.getScriptLock();
  lock.waitLock(20000);
  try {
    getSheet_().appendRow([new Date()].concat([d.name, d.org, d.email, d.type, d.message, d.lang].map(plain_)));
  } finally {
    lock.releaseLock();
  }
}

function notify_(d) {
  MailApp.sendEmail({
    to: Session.getEffectiveUser().getEmail(),
    replyTo: d.email,
    subject: '【お問い合わせ】' + d.name + (d.org ? '（' + d.org + '）' : ''),
    body: [
      'サイトからお問い合わせがありました。',
      'このメールに返信すると、そのまま相手に届きます。',
      '',
      'お名前：' + d.name,
      '組織名：' + (d.org || '（未記入）'),
      'メール：' + d.email,
      '種類　：' + (d.type || '（未選択）'),
      'ページ：' + (d.lang === 'en' ? '英語版' : '日本語版'),
      '',
      '――― ご相談内容 ―――',
      d.message,
    ].join('\n'),
    name: 'KICK-TEE LAB お問い合わせ',
  });
}

/**
 * 自動返信。他人のアドレスを入れて迷惑メールの踏み台にされないように、
 * 入力された相談内容は本文に載せず、同じ宛先へは6時間に1通までにする。
 */
function reply_(d) {
  if (MailApp.getRemainingDailyQuota() <= KEEP_QUOTA) return;
  const cache = CacheService.getScriptCache();
  const key = 'reply:' + Utilities.base64EncodeWebSafe(
    Utilities.computeDigest(Utilities.DigestAlgorithm.SHA_256, d.email.toLowerCase()));
  if (cache.get(key)) return;
  cache.put(key, '1', 21600);

  const name = safeName_(d.name);
  const mail = d.lang === 'en' ? {
    subject: 'Thank you for contacting KICK-TEE LAB',
    body: [
      name ? 'Dear ' + name + ',' : 'Hello,',
      '',
      'Thank you for contacting KICK-TEE LAB. Your message has been received.',
      'I will read it and get back to you by email.',
      '',
      'This is an automatic reply. If you did not contact KICK-TEE LAB, please ignore this email.',
      '',
      'Kosuke Kikuchi',
      'KICK-TEE LAB',
      'https://www.kick-tee-lab.com/en/',
    ],
  } : {
    subject: '【KICK-TEE LAB】お問い合わせありがとうございます',
    body: [
      name ? name + ' 様' : 'お問い合わせいただいた方へ',
      '',
      'KICK-TEE LAB の菊地です。',
      'お問い合わせいただき、ありがとうございます。',
      '内容を確認のうえ、メールでご連絡します。',
      '',
      'このメールは自動でお送りしています。',
      'お心当たりのない場合は、お手数ですが破棄してください。',
      '',
      'KICK-TEE LAB（キックティーラボ）',
      '代表 菊地 康介',
      'https://www.kick-tee-lab.com/',
    ],
  };
  MailApp.sendEmail({ to: d.email, subject: mail.subject, body: mail.body.join('\n'), name: 'KICK-TEE LAB' });
}

function isEmail_(s) {
  return /^[^\s@,;<>"]+@[^\s@,;<>"]+\.[^\s@,;<>"]+$/.test(s);
}

function oneLine_(s) {
  return s.replace(/\s+/g, ' ');
}

/** 名前の欄に宣伝文や URL が入っていたら、自動返信には載せない */
function safeName_(s) {
  return s.length <= 40 && !/[:\/@]|www|\.[a-z]{2}/i.test(s) ? s : '';
}

/** 「=」などで始まる入力が、表の中で数式として動かないようにする */
function plain_(s) {
  return /^[=+\-@]/.test(s) ? "'" + s : s;
}

function json_(o) {
  return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON);
}
