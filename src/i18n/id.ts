import type { Dict } from "@/i18n/en";

// Kamus bahasa Indonesia. Bentuknya dipaksa sama dengan en.ts lewat tipe Dict.
export const id: Dict = {
  htmlLang: "id",
  ui: {
    skip: "Lewati ke isi",
    homeAria: "skill-cheatsheet, ke beranda",
    navMain: "Navigasi utama",
    navMobile: "Navigasi utama (ponsel)",
    language: "Bahasa",
    langEn: "English",
    langId: "Bahasa Indonesia",
    github: "GitHub",
    copy: "Salin",
    copied: "Tersalin",
    copiedStatus: "Perintah tersalin",
    themeToggle: "Ganti antara mode terang dan gelap",
    themeToLight: "Ganti ke mode terang",
    themeToDark: "Ganti ke mode gelap",
  },
  nav: { home: "Beranda", catalog: "Katalog", how: "Cara kerja" },
  pages: {
    home: {
      title: "skill-cheatsheet: ubah repo skill jadi cheatsheet interaktif",
      description:
        "Plugin untuk agen coding. Beri URL repo skill, dapat satu index.html luring yang sudah diuji di browser: kartu per skill, diagram, pemilih tugas, dan skenario.",
    },
    catalog: {
      title: "Katalog cheatsheet | skill-cheatsheet",
      description:
        "Sembilan cheatsheet interaktif dari repo skill publik, plus bagian Meta untuk plugin skill-cheatsheet dan inisiasi.",
    },
    how: {
      title: "Cara kerja | skill-cheatsheet",
      description:
        "Alur skill-cheatsheet: census, draft data, build, verify, plus mode update dengan census_diff, dua agent, dan hook PostToolUse.",
    },
    aliasTitle: "Cara kerja | skill-cheatsheet",
    detailTitle: "Cheatsheet {name} | skill-cheatsheet",
    detailDescription: "Cheatsheet tidak resmi untuk {repo}. {count}, dibuat dari {from}.",
  },
  hero: {
    title: "Ubah repo skill jadi <m>cheatsheet interaktif</m>",
    titleIn: "dalam",
    titleFull: "Ubah repo skill jadi cheatsheet interaktif dalam bahasamu.",
    lead:
      "Kasih agenmu satu URL repo skill. Ia membaca repo, menulis <b>satu index.html</b> yang jalan luring, lalu <u>memeriksa halaman itu di browser</u>.",
    install: "Pasang skill-nya",
    installLabel: "Pasang dengan npx skills",
    note:
      "Butuh <c>python3</c> dan <c>git</c>. Tahap verify juga butuh <m4>Playwright dan Chrome sistem</m4>.",
    statsCaption: "Isi plugin menurut census kit.",
    stats: { skill: "skill", agent: "agent", hook: "hook PostToolUse", script: "skrip Python" },
  },
  how: {
    eyebrow: "Cara kerja",
    title: "Empat langkah, <u>masing-masing punya skrip</u>",
    teaserLead:
      "Census, draft data, build, lalu verify di browser. Kalau repo berubah, jalur yang sama jalan lagi lewat census_diff.",
    teaserLink: "Lihat alur lengkap",
    lead:
      "Klik sebuah kotak untuk melihat apa yang dikerjakan langkah itu dan apa keluarannya. Tab kedua menunjukkan cara memperbarui cheatsheet yang sudah ada.",
    modeLabel: "Mode",
    tabNew: "Buat baru",
    tabUpdate: "Mode update",
    flowNewLabel: "Alur pembuatan",
    flowUpdateLabel: "Alur update",
    output: "Keluaran",
    manualEdit: "edit manual",
    agentsEyebrow: "Agent dan hook",
    agentsTitle: "Yang menulis dipisah dari <m2>yang menilai</m2>",
    agentsLead:
      "Skill memegang resep enam langkah. Dua agent dan hook baru ikut kalau kamu memasangnya sebagai plugin Claude Code.",
    flow: {
      census: {
        label: "Census",
        brief: "Mendata setiap skill, perintah, agen, dan hook.",
        text: "Memindai repo: mendaftar semua SKILL.md, frontmatter-nya, perintah, agent, hook, manifest, dan baris pasang di README. Jumlah kartu diambil dari folder, bukan dari klaim README.",
        out: "census.json",
      },
      draft: {
        label: "Draft data",
        brief: "Mengisi temuan census dan menandai sisanya untuk agen.",
        text: "Mengisi data dari hasil census: nama, kutipan deskripsi, jumlah, versi, commit, tanggal WIB, lisensi, dan usulan campuran lima warna. Sisanya diberi tanda TODO-TEXT untuk ditulis agen, dalam bahasa yang kamu pilih, setelah membaca tiap SKILL.md.",
        out: "draft data + tanda TODO-TEXT",
      },
      build: {
        label: "Build",
        brief: "Menggabungkan templat dan data jadi satu halaman luring.",
        text: "Menggabungkan bagian template dan data jadi satu index.html yang jalan luring.",
        out: "index.html",
      },
      verify: {
        label: "Verify",
        brief: "Membuka halaman di Chrome dan menjalankan semua gerbang mutu.",
        text: "Membuka halaman di Chrome sistem pada 1280x800 dan 390x844, lalu menjalankan semua gerbang mutu. Setelah lulus, screenshot viewport diperiksa dengan mata.",
        out: "PASS atau FAIL dengan angka",
      },
      census2: {
        label: "Census baru",
        brief: "Memindai ulang repo dan menyimpan census lama sebagai acuan.",
        text: "Memindai ulang repo ke census baru. Census lama tetap disimpan sebagai baseline.",
        out: "census.json baru",
      },
      diff: {
        label: "Diff",
        brief: "Membandingkan census lama dan baru, lalu mendata perubahannya.",
        text: "Membandingkan census lama dan baru. Kode keluar: 0 tidak berubah, 1 ada perubahan, 2 error.",
        out: "daftar skill yang ditambah, dihapus, diganti nama, atau berubah",
      },
      edit: {
        label: "Tambal data",
        brief: "Menambal hanya kartu dan fakta yang disebut di diff.",
        text: "Menambal hanya yang disebut diff: kartu, baris cheat, referensi skenario, hitungan, baris pasang, versi, commit, dan tanggal.",
        out: "draft data diperbarui",
      },
      build2: {
        label: "Build",
        brief: "Membangun ulang halaman dari data yang sudah diubah.",
        text: "Menyusun ulang index.html dari data yang diperbarui.",
        out: "index.html",
      },
      verify2: {
        label: "Verify",
        brief: "Menjalankan gerbang yang sama dengan jumlah kartu yang baru.",
        text: "Jalan lagi dengan jumlah kartu yang baru. Gerbang mutunya sama seperti pembuatan awal.",
        out: "PASS atau FAIL dengan angka",
      },
    },
  },
  inside: {
    eyebrow: "Isi plugin",
    title: "Satu skill, dua agent, <m2>satu hook</m2>, enam skrip",
    lead:
      "Skill memegang resepnya. Agent memisahkan membaca dari memverifikasi, jadi yang menilai bukan yang menulis.",
    note:
      "Agent dan hook baru ikut kalau dipasang sebagai plugin Claude Code. Lewat <c>npx skills</c> atau salin manual, yang terbawa adalah skill dan skrip.",
    kinds: { skill: "Skill", agent: "Agent", hook: "Hook", script: "Skrip", template: "Template" },
    items: {
      skill: {
        name: "skill-cheatsheet",
        text: "Resep enam langkah: census, baca, draft, build, verify, lihat. Jalan saat kamu memberi URL atau path repo skill.",
      },
      reader: {
        name: "repo-reader",
        text: "Clone dangkal kalau diberi URL, jalankan census, lalu tulis facts.md. Ia tidak menulis halaman. Di mode update ia menjalankan census_diff.",
      },
      verifier: {
        name: "cheatsheet-verifier",
        text: "Menjalankan verify.py dan hex_check.py, melihat screenshot, lalu melapor PASS atau FAIL dengan angka. Ia tidak mengedit dan tidak boleh melonggarkan gerbang.",
      },
      hook: {
        name: "PostToolUse",
        text: "Setelah Write atau Edit, menjalankan hex_check.py dengan batas 15 detik. Hanya memberi peringatan (warna di luar daftar, scroll into view, backdrop filter, tanda pisah em dan en) dan tidak pernah memblokir.",
      },
      scripts: {
        name: "6 skrip Python",
        text: "repo_census, draft_data, census_diff, build, verify, hex_check. Jalankan dengan python3.",
      },
      template: {
        name: "Template 7 bagian",
        text: "Kerangka halaman tujuh bagian yang dirakit build.py, plus AGENTS.md dan DESIGN.md sebagai referensi aturan desain.",
      },
    },
  },
  quality: {
    eyebrow: "Standar mutu",
    title: "Halaman dianggap selesai kalau <u>semua gerbang lulus</u>",
    lead: "verify.py keluar dengan kode 0 kalau lulus dan 1 kalau gagal. Ia tidak pernah mengubah halamannya.",
    gates: {
      js: { k: "0", t: "Error JavaScript", d: "Nol error di 1280 dan 390, termasuk setelah semua interaksi diuji." },
      overflow: { k: "0", t: "Overflow horizontal", d: "overflowX tetap 0, juga sesudah halaman digulir." },
      colors: { k: "10", t: "Warna yang diizinkan", d: "Hanya lima pastel dan lima netral. Hex lain membuat gagal." },
      cards: { k: "=", t: "Kartu sama dengan skill", d: "Jumlah kartu harus sama dengan jumlah skill hasil census." },
      scroll: { k: "18,5", t: "ms batas median gulir", d: "Median waktu frame saat digulir harus di bawah 18,5 ms." },
      interactions: { k: "10+", t: "Interaksi diuji", d: "Diagram, pencarian, chip, kartu, tugas, skenario, salin, dan tab pasang." },
      banned: { k: "3", t: "Pola terlarang", d: "Tidak ada scroll into view, backdrop filter, atau content-visibility pada section." },
      todo: { k: "0", t: "TODO-TEXT tersisa", d: "Gagal selama masih ada tanda TODO-TEXT atau placeholder draft." },
    },
  },
  install: {
    eyebrow: "Pasang",
    title: "Pasang dengan tiga cara, lalu <m5>minta dalam satu kalimat</m5>",
    lead:
      "Pilih satu. Plugin Claude Code satu-satunya jalur yang ikut membawa dua agent dan hook.",
    tabsLabel: "Cara pasang",
    methods: {
      plugin: {
        title: "Plugin Claude Code",
        steps: ["Tambah marketplace", "Pasang plugin"],
        note: "Satu-satunya jalur yang ikut membawa 2 agent dan hook PostToolUse.",
      },
      npx: {
        title: "npx skills",
        steps: ["Pasang skill"],
        note: "Membawa skill dan skrip. Agent dan hook tidak ikut.",
      },
      manual: {
        title: "Salin manual",
        steps: ["Clone repo", "Salin folder skill"],
        note: "Untuk Cursor atau Codex, salin ke .cursor/skills/ atau ~/.codex/skills/. Jalankan skrip dengan python3 dan jangan mengandalkan bit eksekusi.",
      },
    },
    askTitle: "Lalu minta ke agen",
    prompt: "Buatkan cheatsheet untuk {url}",
    askText: "Ganti URL dengan repo skill yang kamu mau. Hasilnya folder <c><repo>-cheatsheet/</c> berisi <b>index.html</b>.",
    askNeeds: "Butuh <c>python3</c> dan <c>git</c>. Tahap verify butuh Playwright dan Chrome sistem.",
  },
  catalogTeaser: {
    eyebrow: "Katalog",
    title: "Sembilan cheatsheet <m3>yang sudah dibuat</m3>",
    lead:
      "Ini hasil lokal dari repo publik masing-masing pemilik, bukan situs resmi mereka. Katalog memuat daftar lengkapnya dan membuka tiap cheatsheet.",
    metaNote: "Katalog juga punya bagian Meta untuk {names}.",
    and: " dan ",
    open: "Buka katalog",
  },
  catalog: {
    eyebrow: "Katalog",
    title: "Sembilan cheatsheet dari <m3>repo publik</m3>",
    lead:
      "Semua halaman di sini hasil lokal dari kit skill-cheatsheet. Tidak ada yang situs resmi pemilik repo. Tautan GitHub atau beranda resmi pemiliknya ada di tiap kartu dan di tiap halaman cheatsheet.",
    metaEyebrow: "Meta",
    metaTitle: "Tentang <m>plugin dan alat</m> cyuberpunk",
    metaLead:
      "Dipisah dari lima di atas, karena ini cheatsheet untuk plugin skill-cheatsheet dan inisiasi, bukan untuk bundle skill milik orang lain.",
    openCheatsheet: "OPEN",
    shotAlt: "Tangkapan layar cheatsheet {name}: bagian atas halaman",
  },
  detail: {
    sectionLabel: "Sumber resmi",
    back: "Kembali ke katalog",
    officialGithub: "Sumber resmi di GitHub: {name}",
    officialHome: "Beranda resmi: {name}",
    officialBulletin: "Sumber resmi: {name}",
    officialNpm: "Sumber resmi di npm: {name}",
    frameTitle: "Cheatsheet {name}",
    openFull: "Buka layar penuh",
    download: "Unduh index.html",
  },
  alias: {
    title: "Halaman ini pindah",
    before: "Alamat yang benar adalah",
    after: ".",
  },
  notFound: {
    title: "Halaman ini <m4>tidak ada</m4>.",
    text: "Alamatnya mungkin salah ketik, atau halamannya memang belum pernah dibuat.",
    home: "Kembali ke beranda",
  },
  footer: {
    about: "Plugin untuk membuat cheatsheet interaktif dari repo skill.",
    legal: "MIT. Copyright 2026 cyuberpunk",
    code: "Kode: {link}.",
  },
  faq: {
    eyebrow: "FAQ",
    title: "<m4>Pertanyaan</m4> yang umum",
    items: [
      { q: "Apa yang dihasilkan?", a: "Satu index.html yang jalan luring: kartu per skill, diagram, pemilih tugas, skenario, dan tabel cheat. Ditulis dalam bahasa yang kamu minta." },
      { q: "Bahasa apa saja yang bisa ditulis?", a: "Apa saja. Sebut satu di permintaanmu (misalnya \"dalam bahasa Jepang\"). Kalau tidak, ia memakai bahasa yang kamu pakai menulis, dan kembali ke English kalau tidak jelas. English dan Indonesia sudah siap pakai; untuk bahasa lain agen menerjemahkan tabel antarmuka dulu, lalu menulis tiap kartu dalam bahasa itu. Nama perintah dan kode tidak diterjemahkan." },
      { q: "Butuh apa di komputer?", a: "python3 dan git. Tahap verify juga perlu Playwright dan Chrome sistem (pip install playwright). Tanpa itu halaman tetap bisa dibuat, tapi gerbang mutu tidak bisa dijalankan." },
      { q: "Di mana kodenya?", a: "github.com/cyuberpunk/skill-cheatsheet, berlisensi MIT. Repo itu memuat plugin dan kode situs ini." },
      { q: "Apakah plugin ini sudah dicek dengan claude plugin validate?", a: "Sudah. Perintahnya lolos untuk plugin dan untuk manifest marketplace (Claude Code 2.1.332). Ia hanya memberi peringatan bahwa ikon belum diatur. Skrip build dan verify di kit juga sudah jalan pada lima repo contoh di atas." },
      { q: "Bagaimana kalau repo yang dibaca berubah?", a: "Pakai mode update. census_diff membandingkan census lama dan baru, lalu hanya bagian yang berubah yang diedit. Kode keluar 0 berarti tidak ada perubahan, 1 ada perubahan, 2 error." },
      { q: "Apakah halaman contoh itu situs resmi pemilik repo?", a: "Bukan. Itu hasil lokal dari kit ini, dibuat dari repo publik masing-masing pemilik dan dan ditampilkan di sini hanya sebagai contoh keluaran. Tiap halaman detail menautkan sumber resminya." },
      { q: "Lisensinya apa?", a: "MIT. Hak cipta 2026 yara." },
    ],
  },
  catalogItems: {
    "cursor-pstack": {
      countLabel: "63 skill",
      builtFrom: "v0.15.51, commit c6a1d76, 11 Des 2026, MIT, Lauren Tan",
      blurb:
        "Plugin pstack dari repo cursor/plugins. Cheatsheet ini dibuat dari folder pstack di repo itu, bukan dari poteto/pstack, yang mengembalikan 404.",
      official: ["GitHub (cursor/plugins, folder pstack)"],
    },
    "addyosmani-agent-skills": {
      countLabel: "26 skill",
      builtFrom: "plugin v0.6.19, commit 57d90c8, MIT",
      blurb: "Juga memuat 10 perintah, 5 agent, dan 7 berkas hook, dari repo publik addyosmani/agent-skills.",
      official: ["GitHub (addyosmani/agent-skills)"],
    },
    "mattpocock-skills": {
      countLabel: "40 skill",
      builtFrom: "plugin v1.3.2, commit 8497ce4, 12 Des 2026, MIT",
      blurb: "27 resmi, 9 beta, 4 lain-lain, dari repo publik mattpocock/skills.",
      official: ["GitHub (mattpocock/skills)", "Buletin AI Hero (tautan README)"],
    },
    "obra-superpowers": {
      countLabel: "15 skill",
      builtFrom: "v7.0.2, commit 22f0b46, MIT",
      blurb: "15 skill dari rencana sampai merge, dari repo publik obra/superpowers.",
      official: ["GitHub (obra/superpowers)"],
    },
    "emilkowalski-skills": {
      countLabel: "22 skill",
      builtFrom: "plugin v1.0.0, tidak ada tag rilis, commit 8191efe, 10 Des 2026, MIT",
      blurb: "5 di antaranya khusus dipanggil pengguna, dari repo publik emilkowalski/skills.",
      official: ["GitHub (emilkowalski/skills)", "Beranda resmi (aiforui.dev/skills)"],
    },
    "nutlope-hallmark": {
      countLabel: "1 skill",
      builtFrom: "plugin v2.0.0, tidak ada tag rilis, commit 04977e1, 11 Nov 2026, MIT",
      blurb:
        "Satu skill untuk mendesain halaman yang tidak terlihat buatan AI, dari repo publik Nutlope/hallmark (hanya folder skills/hallmark). 9 skenario, diambil dari README dan SKILL.md.",
      official: ["GitHub (Nutlope/hallmark, folder skills/hallmark)", "Homepage resmi (usehallmark.com)"],
    },
    "pbakaus-impeccable": {
      countLabel: "1 skill",
      builtFrom: "paket v4.13.1, tidak ada tag rilis, commit 2c8eadf, 6 Des 2026, Apache-2.0",
      blurb:
        "Satu skill dengan 24 perintah plus CLI detect, dari repo publik pbakaus/impeccable. 35 berkas agen dan 7 hook adalah salinan skill yang sama per tool.",
      official: ["GitHub (pbakaus/impeccable)", "Homepage resmi (impeccable.style)"],
    },
    "miqdadbadjuber-anti-slop": {
      countLabel: "7 skill",
      builtFrom: "paket v4.0.2, tag v4.0.2, commit 80ff9f6, 4 Des 2026, MIT",
      blurb:
        "Dimuat sebagai tujuh skill dan ditutup laporan Delivery Gate, dari repo publik miqdadbadjuber/anti-slop. Lima kelompok di halaman adalah pengelompokan kami sendiri.",
      official: ["GitHub (miqdadbadjuber/anti-slop)"],
    },
    "jakubkrehel-skills": {
      countLabel: "17 skill",
      builtFrom: "plugin v1.23.0, tidak ada tag rilis, commit 672ae44, 19 Nov 2026, MIT",
      blurb:
        "17 skill untuk antarmuka produk, dari repo publik jakubkrehel/skills. Lima kelompok di halaman adalah pengelompokan kami sendiri.",
      official: ["GitHub (jakubkrehel/skills)", "Homepage resmi (interfaces.dev)"],
    },
    "alchaincyf-nuwa-skill": {
      countLabel: "16 skill",
      builtFrom: "SKILL.md v2.0.2, setelah tag v2.0.2, commit f6bd92f, 11 Des 2026, MIT",
      blurb:
        "Nuwa menyuling seseorang menjadi skill perspektif, dan memuat 15 skill yang sudah dibuatnya (14 tokoh, 1 topik), dari repo publik alchaincyf/nuwa-skill. Sumbernya berbahasa Mandarin; halaman ini sudah diterjemahkan.",
      official: ["GitHub (alchaincyf/nuwa-skill)"],
    },
    "cyuberpunk-skill-cheatsheet": {
      countLabel: "1 skill",
      builtFrom: "plugin v0.1.0, belum ada tag rilis, MIT",
      blurb:
        "Halaman tentang plugin ini sendiri: 1 skill, 2 agent, 1 hook, dan 6 skrip. Sumbernya repo GitHub yang juga memuat situs ini.",
      official: ["GitHub (cyuberpunk/skill-cheatsheet)"],
    },
    "cyuberpunk-inisiasi": {
      countLabel: "2 skill",
      builtFrom:
        "berkas mcp/package.json 0.1.1, tidak ada tag rilis, commit 097d58f, 29 Nov 2026, GPL-3.0-or-later. Paket npm yang terbit: 0.1.0",
      blurb:
        "2 skill: inisiasi memulai proyek dan selera menyimpan preferensimu. MCP server lokal dengan 10 tool, katalog 439 skill, dan 56 file SoT adalah yang dipakai skill itu, bukan skill yang dikirim repo.",
      official: ["GitHub (cyuberpunk/inisiasi)", "Paket npm inisiasi"],
    },
  },
};
