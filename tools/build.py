# KICK-TEE LAB のページを作るプログラム
# 使い方: リポジトリの一番上で  python3 tools/build.py
# 日本語5ページと英語5ページ (en/) の HTML を作り直します。CSS と画像は css/ と img/ をそのまま使います。
import hashlib
import os
import pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent


def ver(path):
    """CSS や JS の中身から作る番号。中身が変わると番号も変わり、ブラウザに残った古いファイルが使われない"""
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()[:8]


CHANGED = set()  # 中身が変わったページの URL（sitemap.xml の更新日に使う）
FORM = 'https://docs.google.com/forms/d/e/1FAIpQLSf2J43mxwqOUVu7-oNZ2ZGml4YvqPDyFlA1a7n66mblHvHuCA/viewform'
# お問い合わせフォームの受け取り先（tools/contact-form.gs を公開した URL）。空の間は Google フォームへのボタンを出す
CONTACT_API = os.environ.get('KTL_CONTACT_API', 'https://script.google.com/macros/s/AKfycbzqMHWXfbN2uYHyt51yscm-9I5r2JTjiiO8-AjSUHtbUhwI1am40LvzllsnVbMMmUAVWA/exec')
NAV = {
    'ja': [('services.html', 'サービス'), ('works.html', '取り組み事例'), ('about.html', 'プロフィール'), ('contact.html', 'お問い合わせ')],
    'en': [('services.html', 'Services'), ('works.html', 'Case studies'), ('about.html', 'Profile'), ('contact.html', 'Contact')],
}


def tbc(t):
    return ''


def page(lang, fname, title, desc, main):
    pre = '' if lang == 'ja' else '../'
    out = ROOT if lang == 'ja' else ROOT / 'en'
    out.mkdir(exist_ok=True)
    nav = '\n      '.join(
        f'<a href="{h}"{" aria-current=page" if h == fname else ""}>{t}</a>' for h, t in NAV[lang])
    other = f'en/{fname}' if lang == 'ja' else f'../{fname}'
    switch = (f'<span aria-current="true">JA</span><a href="{other}" hreflang="en" lang="en">EN</a>' if lang == 'ja'
              else f'<a href="{other}" hreflang="ja" lang="ja">JA</a><span aria-current="true">EN</span>')
    full = TITLES[lang].get(fname) or f'{title} | KICK-TEE LAB'
    tail = '' if fname == 'index.html' else fname
    url = f"https://www.kick-tee-lab.com/{'' if lang == 'ja' else 'en/'}{tail}"
    ld = LD[lang] if fname in ('index.html', 'about.html') else ''
    html = f'''<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{full}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="KICK-TEE LAB">
<meta property="og:title" content="{full}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="https://www.kick-tee-lab.com/img/ogp.png">
<meta property="og:locale" content="{'ja_JP' if lang == 'ja' else 'en_US'}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="{pre}img/favicon-192.png?v=3" type="image/png" sizes="192x192">
<link rel="apple-touch-icon" href="{pre}img/apple-touch-icon.png?v=3">
{ld}<link rel="alternate" hreflang="ja" href="https://www.kick-tee-lab.com/{tail}">
<link rel="alternate" hreflang="en" href="https://www.kick-tee-lab.com/en/{tail}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Zen+Kaku+Gothic+New:wght@400;500;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{pre}css/site.css?v={ver('css/site.css')}">
</head>
<body>
<header class="top">
  <div class="wrap">
    <a class="logo" href="index.html"><img src="{pre}img/logo.png" alt="KICK-TEE LAB" width="1036" height="132"></a>
    <nav class="nav" aria-label="{'メニュー' if lang == 'ja' else 'Menu'}">
      {nav}
    </nav>
    <p class="lang" aria-label="Language">{switch}</p>
  </div>
</header>
<main>
{main.replace('IMG/', pre + 'img/')}
</main>
<footer>
  <div class="wrap"><span>© 2026 KICK-TEE LAB</span><span>{'代表 菊地康介' if lang == 'ja' else 'Kosuke Kikuchi'}</span></div>
</footer>
</body>
</html>
'''
    path = out / fname
    if not path.exists() or path.read_text(encoding='utf-8') != html:
        CHANGED.add(url)
    path.write_text(html, encoding='utf-8')


TITLES = {
    'ja': {'index.html': 'KICK-TEE LAB（キックティーラボ）｜代表 菊地康介',
            'about.html': '菊地康介（Kosuke Kikuchi）プロフィール | KICK-TEE LAB'},
    'en': {'index.html': 'KICK-TEE LAB | Kosuke Kikuchi',
            'about.html': 'Kosuke Kikuchi (菊地康介) Profile | KICK-TEE LAB'},
}
_LD = '<script type="application/ld+json">' + '{"@context": "https://schema.org", "@graph": [{"@type": "Organization", "@id": "https://www.kick-tee-lab.com/#org", "name": "KICK-TEE LAB", "alternateName": ["キックティーラボ", "KICK-TEE LAB（キックティーラボ）"], "url": "https://www.kick-tee-lab.com/", "logo": "https://www.kick-tee-lab.com/img/logo.png", "founder": {"@id": "https://www.kick-tee-lab.com/#kikuchi"}, "foundingDate": "2026-03-04"}, {"@type": "Person", "@id": "https://www.kick-tee-lab.com/#kikuchi", "name": "菊地康介", "alternateName": ["菊地 康介", "Kosuke Kikuchi", "きくち こうすけ"], "jobTitle": "KICK-TEE LAB 代表", "url": "https://www.kick-tee-lab.com/about.html", "image": "https://www.kick-tee-lab.com/img/kikuchi.jpg", "worksFor": {"@id": "https://www.kick-tee-lab.com/#org"}, "alumniOf": {"@type": "CollegeOrUniversity", "name": "筑波大学", "alternateName": "University of Tsukuba"}, "sameAs": ["https://www.instagram.com/kiku_myon/", "https://www.linkedin.com/in/kosukekikuchi/", "https://researchmap.jp/kosuke.kikuchi", "https://scholar.google.com/citations?user=BQ2wavAAAAAJ", "https://www.researchgate.net/profile/Kosuke-Kikuchi-4", "https://orcid.org/0009-0004-9754-8546", "https://github.com/kikumyon", "https://note.com/kiku_myon", "https://x.com/kiku_myon", "https://www.facebook.com/profile.php?id=100093552434795"]}, {"@type": "WebSite", "@id": "https://www.kick-tee-lab.com/#site", "name": "KICK-TEE LAB", "alternateName": "キックティーラボ", "url": "https://www.kick-tee-lab.com/", "inLanguage": ["ja", "en"], "publisher": {"@id": "https://www.kick-tee-lab.com/#org"}}]}' + '</script>\n'
LD = {'ja': _LD, 'en': _LD}

T = {
    'ja': dict(
        steps=[('初回30分の無料相談', 'オンラインで現状をうかがいます。この時点で費用はいただきません。'),
               ('ご提案とお見積もり', '範囲と進め方を整理し、パッケージ価格でご提案します。'),
               ('着手・お渡し', '制作と実装を進め、運用に乗る形でお渡しします。'),
               ('その後のご相談', '必要に応じて、納品後の保守や運用もご相談いただけます。')],
        cta_h='ご相談', cta='まだ形になっていない悩みでも、<br>まずはお気軽にご相談ください。', cta_btn='お問い合わせへ'),
    'en': dict(
        steps=[('Free 30-minute consultation', 'I hear about your situation online. There is no charge at this stage.'),
               ('Proposal and quote', 'I define the scope and approach, and propose a package price.'),
               ('Build and handover', 'I build and implement, and hand it over in a form that runs in daily operations.'),
               ('After handover', 'Maintenance and operation after delivery can be discussed as needed.')],
        cta_h='Contact', cta='Even if it hasn’t taken shape yet,<br>feel free to get in touch.', cta_btn='Contact'),
}


C = {
    'ja': dict(name='お名前', org='組織名', email='メールアドレス', type='ご相談の種類', message='ご相談内容', req='必須', opt='任意',
               pick='選択してください',
               types=['資料・Webサイト・映像などの制作', '業務の仕組みづくり・自動化', '生成AI・業務ツールの活用や研修', 'その他・まだ決まっていない'],
               note='いただいた情報は、お問い合わせへの対応のためだけに使います。', send='送信する', sending='送信しています…',
               ok_h='お問い合わせありがとうございます', ok='内容を受け付けました。確認のうえ、メールでご連絡します。<br>受け付けの確認メールもお送りしています。届かない場合は、迷惑メールのフォルダもご確認ください。',
               ng='送信できませんでした。時間をおいてもう一度お試しいただくか、<a href="{0}" target="_blank" rel="noopener">Googleフォーム</a>からお送りください。',
               btn='お問い合わせフォーム', btn_note='Googleフォームが別のタブで開きます',
               nojs='送信には JavaScript が必要です。使えない場合は<a href="{0}">Googleフォーム</a>からお送りください。'),
    'en': dict(name='Name', org='Organization', email='Email', type='Type of inquiry', message='Message', req='Required', opt='Optional',
               pick='Please select',
               types=['Documents, websites, video and other production', 'Business systems and automation', 'Using generative AI and business tools, or training', 'Other / not decided yet'],
               note='Your information is used only to respond to your inquiry.', send='Send', sending='Sending…',
               ok_h='Thank you for getting in touch', ok='Your message has been received. I will read it and reply by email.<br>A confirmation email is also on its way. If it does not arrive, please check your spam folder.',
               ng='Your message could not be sent. Please try again later, or use the <a href="{0}" target="_blank" rel="noopener">Google Form</a> (in Japanese).',
               btn='Contact form', btn_note='Opens a Google Form (in Japanese) in a new tab',
               nojs='Sending requires JavaScript. If it is not available, please use the <a href="{0}">Google Form</a> (in Japanese).'),
}


def contact_form(lang):
    c = C[lang]
    if not CONTACT_API:
        return f'''<a class="btn dark" href="{FORM}" target="_blank" rel="noopener">{c['btn']} <span aria-hidden="true">→</span></a>
    <p class="small">{c['btn_note']}</p>'''
    req, opt = f"<small>{c['req']}</small>", f"<small>{c['opt']}</small>"
    options = ''.join(f'<option>{t}</option>' for t in c['types'])
    return f'''<form class="cform" id="contact-form" method="post" action="{CONTACT_API}" data-sending="{c['sending']}">
      <input type="hidden" name="lang" value="{lang}">
      <div><label for="f-name">{c['name']}{req}</label><input id="f-name" name="name" autocomplete="name" maxlength="100" required></div>
      <div><label for="f-org">{c['org']}{opt}</label><input id="f-org" name="org" autocomplete="organization" maxlength="200"></div>
      <div><label for="f-email">{c['email']}{req}</label><input id="f-email" name="email" type="email" autocomplete="email" maxlength="254" required></div>
      <div><label for="f-type">{c['type']}{opt}</label><select id="f-type" name="type"><option value="">{c['pick']}</option>{options}</select></div>
      <div><label for="f-message">{c['message']}{req}</label><textarea id="f-message" name="message" maxlength="5000" required></textarea></div>
      <div class="trap" style="position:absolute;left:-9999px" aria-hidden="true"><label for="f-website">Website</label><input id="f-website" name="website" tabindex="-1" autocomplete="off"></div>
      <p class="small">{c['note']}</p>
      <noscript><p class="small">{c['nojs'].format(FORM)}</p></noscript>
      <div class="notice" id="contact-error" role="alert" tabindex="-1" hidden><p>{c['ng'].format(FORM)}</p></div>
      <button class="btn dark" type="submit">{c['send']} <span aria-hidden="true">→</span></button>
    </form>
    <div class="notice" id="contact-done" role="status" tabindex="-1" hidden><h3>{c['ok_h']}</h3><p>{c['ok']}</p></div>
    <script src="/js/contact.js?v={ver('js/contact.js')}" defer></script>'''


def steps(lang):
    return '<ol class="steps">' + ''.join(f'<li><b>{a}</b><span>{b}</span></li>' for a, b in T[lang]['steps']) + '</ol>'


def cta(lang):
    t = T[lang]
    return f'''</div>
<section class="band">
  <div class="wrap row">
    <h2>{t['cta_h']}</h2>
    <div>
      <h3>{t['cta']}</h3>
      <a class="btn" href="contact.html">{t['cta_btn']} <span aria-hidden="true">→</span></a>
    </div>
  </div>
</section>
<div class="wrap">'''


def works(items):
    return '<ul class="works">' + ''.join(
        f'<li><div><b>{t}</b>{f"<span class=who>{w}</span>" if w else ""}</div><p>{d}</p><span class="tag">{g}</span></li>'
        for t, w, d, g in items) + '</ul>'


W = {
    'ja': [('スポーツ競技団体の業務支援', '公益社団法人日本アメリカンフットボール協会（JAFA）', '強化育成・指導者育成・国際事業に関わる業務を担当。資料の構成設計と制作、IMGアカデミーから来日するコーチの受け入れ（手配・調整）、日本スポーツ振興センター（JSC）関連の公募資料の作成、イベントの報告書の執筆など。', 'CREATE'),
           ('大学研究室のWebサイト制作', '大学研究室', 'Google Sitesで制作。目的・戦略をまとめた仕様書づくりから、ページ構成・掲載内容まで担当。', 'CREATE'),
           ('ランディングページ制作', '個人事業主', '個人事業主向けのランディングページを制作。', 'CREATE'),
           ('スポーツ映像の撮影・編集', 'ラクロス選手', '撮影から、AIを使った構成・編集、納品・公開までの流れを最適化。', 'CREATE'),
           ('メール配信システムの構築と運用', '個人事業主', 'ニュースレターの一斉配信システムをGoogle Apps Scriptで構築。現在はCRMへの拡張を段階的に進め、保守・開発を継続中。', 'SYSTEM'),
           ('生成AI活用の伴走・コーチング', '大学教員', '生成AIを日々の業務で使えるようにする伴走支援とコーチング。', 'ENABLE')],
    'en': [('Support for a sports federation', 'Japan American Football Association (JAFA)', 'Work across high-performance development, coach education and international programs: structuring and creating materials, hosting coaches visiting from IMG Academy (arrangements and coordination), application documents for Japan Sport Council (JSC) projects, and event reports.', 'CREATE'),
           ('University lab website', 'University research lab', 'Built on Google Sites. Responsible from a specification setting out goals and strategy through page structure and content.', 'CREATE'),
           ('Landing page', 'Sole proprietor', 'A landing page for a sole proprietor.', 'CREATE'),
           ('Sports video shooting and editing', 'Lacrosse player', 'Streamlined the whole flow, from shooting through AI-assisted structuring and editing to delivery and publishing.', 'CREATE'),
           ('Email delivery system: build and operation', 'Sole proprietor', 'Built a bulk delivery system for a newsletter with Google Apps Script. Now being extended step by step into a CRM, with maintenance and development ongoing.', 'SYSTEM'),
           ('Generative AI coaching', 'University faculty', 'Hands-on support and coaching for using generative AI in daily work.', 'ENABLE')],
}

SNS = '''<div class="sns">
      <a href="https://note.com/kiku_myon" target="_blank" rel="noopener">note</a>
      <a href="https://x.com/kiku_myon" target="_blank" rel="noopener">X</a>
      <a href="https://www.instagram.com/kiku_myon/" target="_blank" rel="noopener">Instagram</a>
      <a href="https://www.facebook.com/profile.php?id=100093552434795" target="_blank" rel="noopener">Facebook</a>
      <a href="https://www.linkedin.com/in/kosukekikuchi/" target="_blank" rel="noopener">LinkedIn</a>
    </div>'''

# ================= JA =================
L = 'ja'
page(L, 'index.html', 'ホーム', 'KICK-TEE LAB（キックティーラボ）は、菊地康介が代表を務める事業です。資料・サイト・映像の制作と、業務の仕組み化、生成AI活用の伴走を引き受けています。', f'''<section class="hero">
  <div class="wrap hero-grid">
    <div class="hero-text"><h1><span>あなたのアシスタントとして、</span><span>最大限 TEE-UP します。</span></h1>
    <p class="flow"><b>CREATE<small>つくる</small></b><i>→</i><b>SYSTEM<small>しくみ化</small></b><i>→</i><b>ENABLE<small>内製化</small></b></p></div>
    <img class="teeup" src="IMG/teeup.svg?v=3" alt="" width="240" height="300">
  </div>
</section>

<div class="wrap">
<section class="row">
  <h2>よくあるお悩み</h2>
  <div class="issue">
    <div>
      <h4>こんなこと、ありませんか</h4>
      <ul>
        <li>伝えたい中身はあるのに、伝わる資料にまとまらない</li>
        <li>サイトを一度つくったきり、更新が止まっている</li>
        <li>もっと良いやり方があるのに、非効率な作業を繰り返している</li>
        <li>ツールを入れたが、うまく使いこなせていない</li>
      </ul>
    </div>
    <div class="yes">
      <h4>KICK-TEE LAB による支援</h4>
      <ol>
        <li>構成の設計から、制作・導入まで支援します</li>
        <li>手作業や非効率な作業を、自動で回る仕組みに整えます</li>
        <li>ノウハウをお伝えし、自分たちで動かせる形にします</li>
        <li>お渡ししたあとも、伴走して支援します</li>
      </ol>
    </div>
  </div>
</section>

<section class="row">
  <h2>サービス</h2>
  <div>
    <div class="stages">
      <div class="stage"><h4>CREATE</h4><p class="ja">つくる</p><p>提案資料・報告書などの各種資料、Webサイト・LP、映像、ロゴ・ブランドガイドラインを制作します。</p></div>
      <div class="stage"><h4>SYSTEM</h4><p class="ja">しくみ化</p><p>普段お使いのGoogleのツールなどをつないで作業を自動化し、生成AIも日々の業務に組み込みます。</p></div>
      <div class="stage"><h4>ENABLE</h4><p class="ja">内製化</p><p>生成AIや業務ツールの使い方とノウハウをお伝えし、組織の中に「つくれる人」を育てます。</p></div>
    </div>
    <a class="more" href="services.html">サービスの詳細</a>
  </div>
</section>

<section class="row">
  <h2>取り組み事例</h2>
  <div>
    {works([W['ja'][0], W['ja'][1], W['ja'][4]])}
    <a class="more" href="works.html">取り組み事例をすべて見る</a>
  </div>
</section>

<section class="row">
  <h2>代表</h2>
  <div class="me">
    <figure><img src="IMG/kikuchi.jpg" alt="菊地 康介" width="600" height="392"></figure>
    <div>
      <p class="name">菊地 康介<small>Kosuke Kikuchi</small></p>
      <p class="role">KICK-TEE LAB 代表。筑波大学大学院で大学スポーツとスポーツガバナンスを研究しながら、筑波大学 体育系のリサーチ・アシスタント、体育スポーツ局の大学院生アシスタントとティーチング・アシスタントを務める。</p>
      <a class="more" href="about.html">プロフィール</a>
    </div>
  </div>
</section>

<section class="row">
  <h2>お知らせ</h2>
  <ul class="news">
    <li><time>2026.09</time><span>サービス体系を CREATE／SYSTEM／ENABLE の3段階に再編しました</span></li>
    <li><time>2026.03</time><span>初回30分のオンライン無料相談を受け付けています</span></li>
    <li><time>2026.03</time><a href="https://note.com/kiku_myon/n/nfb958e57bab4" target="_blank" rel="noopener">note：「KICK-TEE LAB」を開業しました。</a></li>
  </ul>
</section>
{cta(L)}
</div>''')

page(L, 'services.html', 'サービス', 'KICK-TEE LABのサービス。CREATE（つくる）、SYSTEM（しくみ化）、ENABLE（内製化）の順に進めます。', f'''<div class="wrap">
<section class="phead">
  <h1>サービス</h1>
  <p>3つのサービスは並列ではなく、順番です。外注し続けなくて済むことを、ゴールに置いています。</p>
</section>

<section class="row">
  <h2>3つの段階</h2>
  <div>
    <div class="stages">
      <div class="stage">
        <h4>CREATE</h4><p class="ja">つくる</p>
        <p>言うべきことは決まっているのに、形にする人がいない。その最後の一工程を引き受けます。</p>
        <ul><li>提案資料・報告書などの各種資料</li><li>Webサイト・LP</li><li>映像（撮影・編集）</li><li>ロゴ・ブランドガイドライン</li></ul>
      </div>
      <div class="stage">
        <h4>SYSTEM</h4><p class="ja">しくみ化</p>
        <p>大がかりなシステムは導入しません。いまお使いのツールと生成AIをつなぎ、いまの体制のまま回るようにします。</p>
        <ul><li>Googleのツールなどをつないだ業務の自動化</li><li>生成AIを日々の業務に組み込む</li><li>業務フローの可視化・文書化</li></ul>
      </div>
      <div class="stage">
        <h4>ENABLE</h4><p class="ja">内製化</p>
        <p>使い方と判断の基準をお渡しし、外部がいなくても回る状態をつくります。</p>
        <ul><li>生成AIや業務ツールの使い方のコーチング・研修</li><li>組織の中に「つくれる人」を育てる</li></ul>
      </div>
    </div>
    <p class="after">納品後の保守や運用のご相談にも対応します。</p>
  </div>
</section>

<section class="row">
  <h2>こんな方へ</h2>
  <ul class="for">
    <li><b>小規模な組織・チーム</b><span>広報や情報システムの専任担当がいない。制作も事務も、誰かの兼務に積み上がっている。</span></li>
    <li><b>研究室・非営利団体</b><span>発信の必要はあるが、つくれる人が内部にいない。</span></li>
    <li><b>個人事業主・専門職の方</b><span>自分の価値を、まだ言葉と形にできていない。</span></li>
    <li><b>ツールが定着しない組織</b><span>ツールを入れたものの、うまく使いこなせていない。</span></li>
  </ul>
</section>

<section class="row">
  <h2>進め方</h2>
  <div>{steps(L)}</div>
</section>
{cta(L)}
</div>''')

page(L, 'works.html', '取り組み事例', 'KICK-TEE LABの取り組み事例。大学研究室のWebサイト、LP、スポーツ映像、メール配信システム、生成AI活用の伴走。', f'''<div class="wrap">
<section class="phead">
  <h1>取り組み事例</h1>
  <p>KICK-TEE LAB として手がけた案件です。</p>
</section>

<section class="row">
  <h2>事例</h2>
  {works(W['ja'])}
</section>
{cta(L)}
</div>''')

page(L, 'about.html', 'プロフィール', '菊地康介（きくち こうすけ／Kosuke Kikuchi）のプロフィール。KICK-TEE LAB 代表。筑波大学大学院で大学スポーツとスポーツガバナンスを研究。経歴と屋号の由来。', f'''<div class="wrap">
<section class="phead">
  <h1>プロフィール</h1>
</section>

<section class="row">
  <h2>代表</h2>
  <div class="me">
    <figure><img src="IMG/kikuchi.jpg" alt="菊地 康介" width="600" height="392"></figure>
    <div>
      <p class="name">菊地 康介<small>きくち こうすけ／Kosuke Kikuchi</small></p>
      <p class="role">KICK-TEE LAB（キックティーラボ）代表（2026年3月〜）</p>
      <div class="body" style="margin-top:24px">
        <p>2026年3月に KICK-TEE LAB を開業。筑波大学大学院で、大学スポーツとスポーツガバナンスの研究をしています。</p>
      </div>
      <p class="links"><a href="https://www.instagram.com/kiku_myon/" target="_blank" rel="noopener">Instagram</a><a href="https://x.com/kiku_myon" target="_blank" rel="noopener">X</a><a href="https://www.facebook.com/profile.php?id=100093552434795" target="_blank" rel="noopener">Facebook</a><a href="https://www.linkedin.com/in/kosukekikuchi/" target="_blank" rel="noopener">LinkedIn</a><a href="https://note.com/kiku_myon" target="_blank" rel="noopener">note</a><a href="https://researchmap.jp/kosuke.kikuchi?lang=ja" target="_blank" rel="noopener">researchmap</a><a href="https://scholar.google.com/citations?user=BQ2wavAAAAAJ" target="_blank" rel="noopener">Google Scholar</a><a href="https://www.researchgate.net/profile/Kosuke-Kikuchi-4" target="_blank" rel="noopener">ResearchGate</a><a href="https://orcid.org/0009-0004-9754-8546" target="_blank" rel="noopener">ORCID</a><a href="https://github.com/kikumyon" target="_blank" rel="noopener">GitHub</a></p>
    </div>
  </div>
</section>

<section class="row">
  <h2>屋号の由来</h2>
  <div class="body">
    <p>KICK-TEE LAB（キックティーラボ）の名前は、キックティーから来ています。キックティーは、アメリカンフットボールのキックオフでボールを支え、蹴り出しやすくする道具です。</p>
    <p>名付け親は山田晋三 氏。周りを支えて押し上げる菊地の仕事のしかたを<span style="white-space:nowrap">「TEE-UP」</span>と表現したことから、この屋号になりました。</p>
    <p>スポーツの現場から始まり、いまは分野を問わず支援しています。</p>
  </div>
</section>

<section class="row">
  <h2>現在</h2>
  <ul class="cv">
    <li><time>2025.01 –</time><div><b>公益社団法人日本アメリカンフットボール協会（JAFA）</b><p>強化育成・指導者育成・国際事業の企画、戦略設計、実行。資料の構成設計と制作、日本スポーツ振興センター（JSC）関連の公募資料の作成、イベントの報告書の執筆も担当。</p></div></li>
    <li><time>2026.10 –</time><div><b>筑波大学大学院 人間総合科学学術院 人間総合科学研究群<br>スポーツ・オリンピック学学位プログラム（TIAS2.0）修士課程</b><p>英語で行われるプログラム。2028年9月修了予定。</p></div></li>
    <li><time>2026 秋</time><div><b>授業「スポーツが変われば、大学が変わる」ティーチング・アシスタント</b><p>筑波大学 体育スポーツ局のティーチング・アシスタントとして、学部授業の運営を補助。</p></div></li>
    <li><time>2026.11 –</time><div><b>筑波大学 体育スポーツ局 大学院生アシスタント</b><p>米国大学スポーツ（NCAA）の調査と筑波大学への応用の検討、スポーツ教育プログラムの開発。</p></div></li>
    <li><time>2026.12 –</time><div><b>筑波大学 体育系 リサーチ・アシスタント</b><p>科研費プロジェクト「米国NCAAにおける日本人留学生アスリートの競技的・学業的・社会文化的適応過程」の研究補助。</p></div></li>
  </ul>
</section>

<section class="row">
  <h2>学歴</h2>
  <ul class="cv">
    <li><time>2022.04 – 2026.03</time><div><b>筑波大学 情報学群 知識情報・図書館学類 知識科学主専攻</b><p>卒業研究「アメリカンフットボール試合観戦者の身体知形成プロセス ―『からだメタ認知』の視座に基づく観戦体験の質的構造化―」。観戦者が試合観戦を通じて身体知を形成していく過程を、複線径路等至性アプローチ（TEA）を用いて質的に構造化した。人工知能学会 第48回身体知研究会で発表（2026年3月）。</p></div></li>
  </ul>
</section>

<section class="row">
  <h2>主な経歴</h2>
  <ul class="cv">
    <li><time>2022 – 2025</time><div><b>筑波大学体育会アメリカンフットボール部 EXCALIBURS</b>
      <ul>
        <li>選手（WR/RB）2年、スタッフ（マネージャー・マーケティング）2年</li>
        <li>主務（代表学生）として、部員約100名のチーム運営と、大学・監督コーチ・保護者・後援会・企業との窓口を担当（2024年12月〜2025年12月）</li>
        <li>スポンサー4社と連携。トレーニングマシンの寄贈、ドリンク提供などを受ける</li>
        <li>部員・コーチ43名へのアンケートで課題を特定し、部内の連絡基盤を Microsoft Teams へ移行</li>
        <li>試合映像の共有回線として Starlink を提案。実証実験で効果とコストを検証し、本番運用へ移行</li>
      </ul></div></li>
    <li><time>2023.08 – 2024.09</time><div><b>筑波大学 体育スポーツ局「TSUKUBA LIVE!」</b>
      <ul>
        <li>日本初の大学主催ホームゲーム事業で、7競技9試合の企画・運営・広報、チケット販売の分析を担当</li>
        <li>9試合のうち2試合は、スポーツ庁の委託事業として行われた国際試合</li>
        <li>平均来場者数 1,000人超</li>
        <li>パリ2024の壮行会で上映する映像を制作</li>
      </ul></div></li>
    <li><time>2025.01 – 05</time><div><b>IMGアカデミー「ASCENDER ELITE GLOBAL BOWL 2025 JAPAN」</b><p>アシスタントディレクター。日本アメリカンフットボール協会と IMGアカデミーが開催した、IMGアカデミーと啓明学院の国際試合で、企画から当日の運営、実施報告までを担当。</p></div></li>
    <li><time>インターン</time><div><b>スポーツ・広告分野でのインターンシップ</b>
      <ul>
        <li>宇都宮ブレックス（B.LEAGUE）：営業・広報・SNS・スポンサー対応</li>
        <li>北海道日本ハムファイターズ（NPB）：フロントオフィス。ファンエンゲージメント施策の企画・実施</li>
        <li>博報堂DYスポーツマーケティング（サマーインターン）</li>
        <li>宣伝会議（サマーインターン）</li>
      </ul></div></li>
  </ul>
</section>

<section class="row">
  <h2>スキル・資格</h2>
  <div>
    <div class="skills">
      <div><h4>制作</h4><ul class="chips"><li>提案資料・プレゼン資料</li><li>Webサイト・LP</li><li>映像の撮影・編集（Premiere Pro）</li><li>デザイン（Photoshop／Illustrator）</li></ul></div>
      <div><h4>仕組み化・生成AI</h4><ul class="chips"><li>Google Apps Script による業務自動化</li><li>API連携</li><li>生成AI（Claude 等）の業務活用</li><li>生成AIの研修・コーチング</li><li>業務フローの可視化・文書化</li></ul></div>
      <div><h4>実務</h4><ul class="chips"><li>プロジェクトマネジメント</li><li>スポンサー営業・企業連携</li><li>英語（英語で学ぶ大学院に在籍）</li></ul></div>
      <div><h4>資格</h4><ul class="chips"><li>日本スポーツ協会公認 アメリカンフットボール（フラッグフットボール）コーチ1</li></ul></div>
    </div>
  </div>
</section>
{cta(L)}
</div>''')

page(L, 'contact.html', 'お問い合わせ', 'KICK-TEE LABへのお問い合わせ。初回30分のオンライン無料相談を受け付けています。', f'''<div class="wrap">
<section class="phead">
  <h1>お問い合わせ</h1>
  <p>まだ形になっていない悩みでも、まずはお気軽にご相談ください。初回30分のオンライン相談は無料です。</p>
</section>

<section class="row">
  <h2>お問い合わせフォーム</h2>
  <div>
    {contact_form(L)}
  </div>
</section>

<section class="row">
  <h2>ご相談の流れ</h2>
  <div>{steps(L)}</div>
</section>
</div>''')

# ================= EN =================
L = 'en'
page(L, 'index.html', 'Home', 'KICK-TEE LAB, run by Kosuke Kikuchi (菊地康介), takes on decks, websites and video, workflow automation, and hands-on support with generative AI.', f'''<section class="hero">
  <div class="wrap hero-grid">
    <div class="hero-text"><h1>I TEE-UP YOU.</h1>
    <p class="flow"><b>CREATE<small>Make</small></b><i>→</i><b>SYSTEM<small>Systemize</small></b><i>→</i><b>ENABLE<small>Hand over</small></b></p></div>
    <img class="teeup" src="IMG/teeup.svg?v=3" alt="" width="240" height="300">
  </div>
</section>

<div class="wrap">
<section class="row">
  <h2>Common challenges</h2>
  <div class="issue">
    <div>
      <h4>Sound familiar?</h4>
      <ul>
        <li>You know what to say, but it isn’t coming together as clear materials</li>
        <li>The website was built once, and updates have stopped</li>
        <li>There’s a better way, but inefficient work keeps being repeated</li>
        <li>A tool was introduced, but isn’t being used well</li>
      </ul>
    </div>
    <div class="yes">
      <h4>Support from KICK-TEE LAB</h4>
      <ol>
        <li>I support you from designing the structure through production and rollout</li>
        <li>I turn manual, inefficient work into systems that run on their own</li>
        <li>I pass on the know-how so you can drive it yourselves</li>
        <li>I keep supporting you after handover</li>
      </ol>
    </div>
  </div>
</section>

<section class="row">
  <h2>Services</h2>
  <div>
    <div class="stages">
      <div class="stage"><h4>CREATE</h4><p class="ja">Make</p><p>Proposals, reports and other materials, websites and landing pages, video, logos and brand guidelines.</p></div>
      <div class="stage"><h4>SYSTEM</h4><p class="ja">Systemize</p><p>I automate work by connecting Google tools and others you already use, and build generative AI into daily work.</p></div>
      <div class="stage"><h4>ENABLE</h4><p class="ja">Hand over</p><p>Passing on how to use generative AI and work tools, and the know-how behind them, to grow people who can make things inside your organization.</p></div>
    </div>
    <a class="more" href="services.html">More about services</a>
  </div>
</section>

<section class="row">
  <h2>Case studies</h2>
  <div>
    {works([W['en'][0], W['en'][1], W['en'][4]])}
    <a class="more" href="works.html">All case studies</a>
  </div>
</section>

<section class="row">
  <h2>Founder</h2>
  <div class="me">
    <figure><img src="IMG/kikuchi.jpg" alt="Kosuke Kikuchi" width="600" height="392"></figure>
    <div>
      <p class="name">Kosuke Kikuchi<small>菊地 康介</small></p>
      <p class="role">Founder of KICK-TEE LAB. While researching university sports and sport governance at the University of Tsukuba graduate school, works there as a research assistant (Institute of Health and Sport Sciences) and as a graduate assistant and teaching assistant (Bureau of Physical Education and Sports).</p>
      <a class="more" href="about.html">Profile</a>
    </div>
  </div>
</section>

<section class="row">
  <h2>News</h2>
  <ul class="news">
    <li><time>2026.09</time><span>Services reorganized into three stages: CREATE / SYSTEM / ENABLE</span></li>
    <li><time>2026.03</time><span>Free 30-minute online consultations now available</span></li>
    <li><time>2026.03</time><a href="https://note.com/kiku_myon/n/nfb958e57bab4" target="_blank" rel="noopener">note: KICK-TEE LAB is open (in Japanese)</a></li>
  </ul>
</section>
{cta(L)}
</div>''')

page(L, 'services.html', 'Services', 'KICK-TEE LAB services: CREATE, SYSTEM and ENABLE, in that order.', f'''<div class="wrap">
<section class="phead">
  <h1>Services</h1>
  <p>The three services are not separate options but steps in order. The goal is that you no longer need to keep outsourcing.</p>
</section>

<section class="row">
  <h2>Three stages</h2>
  <div>
    <div class="stages">
      <div class="stage">
        <h4>CREATE</h4><p class="ja">Make</p>
        <p>You know what needs to be said, but no one can give it shape. I take on that last step.</p>
        <ul><li>Proposals, reports and other materials</li><li>Websites and landing pages</li><li>Video (shooting and editing)</li><li>Logos and brand guidelines</li></ul>
      </div>
      <div class="stage">
        <h4>SYSTEM</h4><p class="ja">Systemize</p>
        <p>No large system rollouts. I connect the tools you already use with generative AI, so things run with the team you have.</p>
        <ul><li>Automation that connects Google and other tools</li><li>Generative AI built into daily work</li><li>Mapping and documenting workflows</li></ul>
      </div>
      <div class="stage">
        <h4>ENABLE</h4><p class="ja">Hand over</p>
        <p>I hand over how to use it and how to decide, so things keep running without outside help.</p>
        <ul><li>Coaching and training on generative AI and work tools</li><li>Growing people who can make things in-house</li></ul>
      </div>
    </div>
    <p class="after">Maintenance and operation after delivery can also be discussed.</p>
  </div>
</section>

<section class="row">
  <h2>Who it’s for</h2>
  <ul class="for">
    <li><b>Small organizations and teams</b><span>No dedicated PR or IT person. Production and admin pile up on top of someone’s main job.</span></li>
    <li><b>Research labs and non-profits</b><span>You need to communicate, but no one inside can make things.</span></li>
    <li><b>Sole proprietors and professionals</b><span>Your value is not yet in words and form.</span></li>
    <li><b>Organizations where tools don’t stick</b><span>A tool was introduced, but isn’t being used well.</span></li>
  </ul>
</section>

<section class="row">
  <h2>How it works</h2>
  <div>{steps(L)}</div>
</section>
{cta(L)}
</div>''')

page(L, 'works.html', 'Case studies', 'KICK-TEE LAB case studies: a university lab website, a landing page, sports video, an email delivery system and generative AI coaching.', f'''<div class="wrap">
<section class="phead">
  <h1>Case studies</h1>
  <p>Projects carried out by KICK-TEE LAB.</p>
</section>

<section class="row">
  <h2>Cases</h2>
  {works(W['en'])}
</section>
{cta(L)}
</div>''')

page(L, 'about.html', 'Profile', 'Profile of Kosuke Kikuchi (菊地康介), founder of KICK-TEE LAB. Researching university sports and sport governance at the University of Tsukuba.', f'''<div class="wrap">
<section class="phead">
  <h1>Profile</h1>
</section>

<section class="row">
  <h2>Founder</h2>
  <div class="me">
    <figure><img src="IMG/kikuchi.jpg" alt="Kosuke Kikuchi" width="600" height="392"></figure>
    <div>
      <p class="name">Kosuke Kikuchi<small>菊地 康介</small></p>
      <p class="role">Founder, KICK-TEE LAB (since March 2026)</p>
      <div class="body" style="margin-top:24px">
        <p>Founded KICK-TEE LAB in March 2026. Researching university sports and sport governance at the University of Tsukuba graduate school.</p>
      </div>
      <p class="links"><a href="https://www.instagram.com/kiku_myon/" target="_blank" rel="noopener">Instagram</a><a href="https://x.com/kiku_myon" target="_blank" rel="noopener">X</a><a href="https://www.facebook.com/profile.php?id=100093552434795" target="_blank" rel="noopener">Facebook</a><a href="https://www.linkedin.com/in/kosukekikuchi/" target="_blank" rel="noopener">LinkedIn</a><a href="https://note.com/kiku_myon" target="_blank" rel="noopener">note</a><a href="https://researchmap.jp/kosuke.kikuchi?lang=en" target="_blank" rel="noopener">researchmap</a><a href="https://scholar.google.com/citations?user=BQ2wavAAAAAJ" target="_blank" rel="noopener">Google Scholar</a><a href="https://www.researchgate.net/profile/Kosuke-Kikuchi-4" target="_blank" rel="noopener">ResearchGate</a><a href="https://orcid.org/0009-0004-9754-8546" target="_blank" rel="noopener">ORCID</a><a href="https://github.com/kikumyon" target="_blank" rel="noopener">GitHub</a></p>
    </div>
  </div>
</section>

<section class="row">
  <h2>About the name</h2>
  <div class="body">
    <p>A kicking tee is the stand that holds the ball at kickoff in American football, making it easier to kick.</p>
    <p>The name was given by Shinzo Yamada, who described Kikuchi’s way of working, supporting and lifting the people around him, as a <span style="white-space:nowrap">“TEE-UP”</span>.</p>
    <p>It started in sports, and now supports work in any field.</p>
  </div>
</section>

<section class="row">
  <h2>Current</h2>
  <ul class="cv">
    <li><time>2025.01 –</time><div><b>Japan American Football Association (JAFA)</b><p>Planning, strategy and execution for high-performance development, coach education and international programs. Also structures and creates materials, prepares application documents for Japan Sport Council (JSC) projects, and writes event reports.</p></div></li>
    <li><time>2026.10 –</time><div><b>Master’s Program in Sport and Olympic Studies (TIAS2.0), Graduate School of Comprehensive Human Sciences, University of Tsukuba</b><p>Taught in English. Expected completion: September 2028.</p></div></li>
    <li><time>Fall 2026</time><div><b>Teaching Assistant, undergraduate course “When Sport Changes, the University Changes”</b><p>Supports the running of the course as a teaching assistant for the University of Tsukuba Bureau of Physical Education and Sports.</p></div></li>
    <li><time>2026.11 –</time><div><b>Graduate Assistant, Bureau of Physical Education and Sports, University of Tsukuba</b><p>Research on US college sports (NCAA) and its application at the University of Tsukuba; development of sport education programs.</p></div></li>
    <li><time>2026.12 –</time><div><b>Research Assistant, Institute of Health and Sport Sciences, University of Tsukuba</b><p>Supports a JSPS KAKENHI project on the athletic, academic and sociocultural adaptation of Japanese student-athletes in the US NCAA.</p></div></li>
  </ul>
</section>

<section class="row">
  <h2>Education</h2>
  <ul class="cv">
    <li><time>2022.04 – 2026.03</time><div><b>University of Tsukuba, School of Informatics, College of Knowledge and Library Sciences (Knowledge Science major)</b><p>Graduation research on how spectators of American football games form embodied knowledge through watching, structuring the viewing experience qualitatively from the perspective of “body meta-cognition” with the Trajectory Equifinality Approach (TEA). Presented at the 48th meeting of the JSAI Special Interest Group on Skill Science (March 2026).</p></div></li>
  </ul>
</section>

<section class="row">
  <h2>Experience</h2>
  <ul class="cv">
    <li><time>2022 – 2025</time><div><b>University of Tsukuba American Football Club EXCALIBURS</b>
      <ul>
        <li>Player (WR/RB) for two years, then staff (manager, marketing) for two years</li>
        <li>As head manager (student representative), ran a team of about 100 members and was the contact point for the university, coaches, parents, the alumni association and companies (Dec 2024 – Dec 2025)</li>
        <li>Partnered with four sponsors, including a donation of training machines and drink supply</li>
        <li>Identified issues through a survey of 43 players and coaches, and moved team communication to Microsoft Teams</li>
        <li>Proposed Starlink as the connection for sharing game video; tested its effect and cost in a trial, then moved it into regular use</li>
      </ul></div></li>
    <li><time>2023.08 – 2024.09</time><div><b>“TSUKUBA LIVE!”, Bureau of Physical Education and Sports, University of Tsukuba</b>
      <ul>
        <li>Japan’s first university-hosted home game program: planning, operations and PR for 9 games across 7 sports, and ticket sales analysis</li>
        <li>2 of the 9 games were international games commissioned by the Japan Sports Agency</li>
        <li>Average attendance of over 1,000</li>
        <li>Produced the video screened at the send-off event for Paris 2024</li>
      </ul></div></li>
    <li><time>2025.01 – 05</time><div><b>IMG Academy, “ASCENDER ELITE GLOBAL BOWL 2025 JAPAN”</b><p>Assistant Director. Handled this international game between IMG Academy and Keimei Gakuin, held by the Japan American Football Association and IMG Academy, from planning through operations to the post-event report.</p></div></li>
    <li><time>Internships</time><div><b>Internships in sports and advertising</b>
      <ul>
        <li>Utsunomiya Brex (B.LEAGUE): sales, PR, social media, sponsor relations</li>
        <li>Hokkaido Nippon-Ham Fighters (NPB): front office; planning and running fan engagement initiatives</li>
        <li>Hakuhodo DY Sports Marketing (summer internship)</li>
        <li>Sendenkaigi (summer internship)</li>
      </ul></div></li>
  </ul>
</section>

<section class="row">
  <h2>Skills and certification</h2>
  <div>
    <div class="skills">
      <div><h4>Production</h4><ul class="chips"><li>Proposal and presentation decks</li><li>Websites and landing pages</li><li>Video shooting and editing (Premiere Pro)</li><li>Design (Photoshop / Illustrator)</li></ul></div>
      <div><h4>Systems and generative AI</h4><ul class="chips"><li>Workflow automation with Google Apps Script</li><li>API integration</li><li>Generative AI (Claude, etc.) in daily work</li><li>Generative AI training and coaching</li><li>Mapping and documenting workflows</li></ul></div>
      <div><h4>Practice</h4><ul class="chips"><li>Project management</li><li>Sponsor sales and corporate partnerships</li><li>English (enrolled in an English-taught graduate program)</li></ul></div>
      <div><h4>Certification</h4><ul class="chips"><li>Japan Sport Association Certified Coach 1, American Football (Flag Football)</li></ul></div>
    </div>
  </div>
</section>
{cta(L)}
</div>''')

page(L, 'contact.html', 'Contact', 'Contact KICK-TEE LAB. The first 30-minute online consultation is free.', f'''<div class="wrap">
<section class="phead">
  <h1>Contact</h1>
  <p>Even if it hasn’t taken shape yet, feel free to get in touch. The first 30-minute online consultation is free.</p>
</section>

<section class="row">
  <h2>Contact form</h2>
  <div>
    {contact_form(L)}
  </div>
</section>

<section class="row">
  <h2>How it works</h2>
  <div>{steps(L)}</div>
</section>
</div>''')
print('ok')


# ---- 404 ページ（GitHub Pages はどの階層でもこの 1 枚を出すので、パスはすべて / から書く）----
NOTFOUND = """<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ページが見つかりません | KICK-TEE LAB</title>
<meta name="robots" content="noindex">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="/img/favicon-192.png?v=3" type="image/png" sizes="192x192">
<link rel="apple-touch-icon" href="/img/apple-touch-icon.png?v=3">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Zen+Kaku+Gothic+New:wght@400;500;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/css/site.css">
</head>
<body>
<header class="top">
  <div class="wrap">
    <a class="logo" href="/"><img src="/img/logo.png" alt="KICK-TEE LAB" width="1036" height="132"></a>
    <nav class="nav" aria-label="メニュー">
      NAVLINKS
    </nav>
    <p class="lang" aria-label="Language"><span aria-current="true">JA</span><a href="/en/" hreflang="en" lang="en">EN</a></p>
  </div>
</header>
<main>
<div class="wrap">
<section class="phead">
  <h1>ページが見つかりません</h1>
  <p>お探しのページは、移動したか削除された可能性があります。</p>
  <p lang="en">The page you are looking for could not be found.</p>
  <p style="margin-top:32px"><a class="btn" href="/">トップへ戻る <span aria-hidden="true">→</span></a></p>
</section>
</div>
</main>
<footer>
  <div class="wrap"><span>© 2026 KICK-TEE LAB</span><span>代表 菊地康介</span></div>
</footer>
</body>
</html>
"""
(ROOT / '404.html').write_text(
    NOTFOUND.replace('/css/site.css', f"/css/site.css?v={ver('css/site.css')}").replace('NAVLINKS', '\n      '.join(f'<a href="/{h}">{t}</a>' for h, t in NAV['ja'])),
    encoding='utf-8')

# ---- sitemap.xml：中身が変わったページだけ、更新日（lastmod）を今日にする ----
import datetime, re
sm = ROOT / 'sitemap.xml'
today = datetime.date.today().isoformat()
xml = sm.read_text(encoding='utf-8')
for loc in sorted(CHANGED):
    xml, n = re.subn(rf'(<loc>{re.escape(loc)}</loc>\s*<lastmod>)[^<]*(</lastmod>)', rf'\g<1>{today}\g<2>', xml)
    if n == 0:
        print('sitemap.xml にない URL:', loc)
sm.write_text(xml, encoding='utf-8')
print('更新したページ:', len(CHANGED))
