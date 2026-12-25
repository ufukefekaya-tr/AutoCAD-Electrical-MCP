# AutoCAD Electrical MCP · Türkçe uygulama rehberi

AutoCAD açmadan bir atölyenin aydınlatma ve kuvvet planlarını DXF olarak oluşturun. İkinci örnekte iki sayfalı bir elektrik şemasını okuyup malzeme listesini ve kabloların hangi uçları bağladığını Excel’de inceleyin.

**[Kurulum](#kurulum) · [Çizim dosyaları](turkce/ornekler/plan) · [BOM ve bağlantı listesi](turkce/ornekler/rapor/ATOLYE_BOM_FROM_TO.xlsx) · [Özgün proje](https://github.com/Dulaj-04/autocad-electrical-mcp) · [English](README.upstream.md)**

![Dört bölümlü atölyenin MCP tarafından oluşturulan birleşik DXF önizlemesi](turkce/ornekler/plan/Z1_Electrical_Complete.png)

*Linux üzerinde yerel MCP sunucusundan alınan DXF önizlemesi. Koyu zemin PNG çıktısına aittir. CAD programında arka plan, görüntüleme ayarına göre değişir.*

## 1. Atölyenin aydınlatma ve kuvvet planı

Örnek betiği [mimari altlığı](turkce/ornekler/girdi/atolye.dxf) üretir. MCP sunucusu bu altlığı referans alır. Uygulama önce cihazları ve sekiz devreye ait rotaları önerir. Her değişiklik önizlenip uygulandıktan sonra dosyalar yeniden okunur.

| Görünüm | Düzenlenebilir dosya | Önizleme | Belge |
|---|---|---|---|
| Mimari altlık | [DXF](turkce/ornekler/plan/Z1_Architectural_Base.dxf) | [PNG](turkce/ornekler/plan/Z1_Architectural_Base.png) | — |
| Aydınlatma | [DXF](turkce/ornekler/plan/Z1_Lighting_Design.dxf) | [PNG](turkce/ornekler/plan/Z1_Lighting_Design.png) | [PDF](turkce/ornekler/plan/Z1_Lighting_Design.pdf) |
| Kuvvet, priz ve klima | [DXF](turkce/ornekler/plan/Z1_Power_Socket_AC_Design.dxf) | [PNG](turkce/ornekler/plan/Z1_Power_Socket_AC_Design.png) | [PDF](turkce/ornekler/plan/Z1_Power_Socket_AC_Design.pdf) |
| Birleşik elektrik planı | [DXF](turkce/ornekler/plan/Z1_Electrical_Complete.dxf) | [PNG](turkce/ornekler/plan/Z1_Electrical_Complete.png) | [PDF](turkce/ornekler/plan/Z1_Electrical_Complete.pdf) |

Toplam 34 öğe bulunur. Bunlar 18 armatür, 7 priz, 3 anahtar, 3 veri prizi, 2 klima bağlantı noktası ve 1 dağıtım panosudur. Örnekte her armatür 24 W kabul edildiği için aydınlatma yükü 432 W çıkar. Aydınlık düzeyi ölçülmedi. [Metraj](turkce/ornekler/rapor/circuit_lengths.xlsx) taslak rotalara dayanır. [Miktar cetvelini](turkce/ornekler/rapor/quantities.xlsx) de inceleyebilirsiniz.

## 2. İki şemadan malzeme ve kablo listesi

Bu örnek kat planından bağımsızdır. [ATOLYE.wdp](turkce/ornekler/girdi/ATOLYE.wdp) ile aynı dizindeki [kumanda](turkce/ornekler/girdi/sayfa1.dxf) ve [sinyal](turkce/ornekler/girdi/sayfa2.dxf) şemaları birlikte okunur. Kodlar ve bileşenler bu deney için üretilmiştir.

| Malzeme | Örnek kod | Etiket | Adet |
|---|---|---|---:|
| Buton | BTN-NO | S1 | 1 |
| Klemens | KLM-01 | X1:1 – X1:4 | 4 |
| Sinyal lambası | LED-01 | H1 | 1 |
| Röle | RLY-01 | K1 | 1 |

[Malzeme listesi · CSV](turkce/ornekler/rapor/bom.csv) · [Kablo listesi · CSV](turkce/ornekler/rapor/from_to.csv) · [Sekiz sayfalı Excel raporu](turkce/ornekler/rapor/ATOLYE_BOM_FROM_TO.xlsx)

Örneğin 102 numaralı iletken, S1 butonunun 14 ucundan K1 rölesinin A1 ucuna gider. İkinci sayfada K1 yardımcı kontağı aynı etikete bağlanır. Altı bağlantı geometriden çıkarıldı. Üretim öncesinde bağlantıları kaynak proje ve AutoCAD Electrical raporlarıyla ayrıca kontrol edin.

## Kurulum

Python 3.10 veya üzeri ve Git gerekir. Komutları kopyanın kökünde çalıştırın. Örnek yeni bir klasör oluşturur. Tekrarlarken çıktı klasörünün adını değiştirin.

### Windows · PowerShell

```powershell
git clone https://github.com/ufukefekaya-tr/AutoCAD-Electrical-MCP.git
cd AutoCAD-Electrical-MCP
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e .
.\.venv\Scripts\acad-electrical-mcp.exe --selftest
.\.venv\Scripts\python.exe turkce\deney.py deneme-01
```

[Windows kurucusu](scripts/install-windows.ps1) varsayılan olarak sanal ortam oluşturur, temel paketi kurar, sunucuyu sınar ve Claude Desktop ayarını yedekleyip düzenler. Ayarın değişmemesi için betiğe `-NoConfig` verin. Betiğin temel kurulumu `pywin32` içermez. Canlı COM bağlantısı için lisanslı AutoCAD Electrical bulunan Windows bilgisayarda ayrıca şu komut gerekir.

```powershell
.\.venv\Scripts\python.exe -m pip install -e ".[autocad]"
```

Canlı araçlar etkin masaüstündeki açık çizimi değiştirebilir. Başlamadan önce test için ayrılmış bir kopya açın. [Canlı kullanım belgesi](docs/live.md).

### Linux · Bash

```bash
git clone https://github.com/ufukefekaya-tr/AutoCAD-Electrical-MCP.git
cd AutoCAD-Electrical-MCP
python3 -m venv .venv
.venv/bin/python -m pip install -e .
.venv/bin/acad-electrical-mcp --selftest
MPLBACKEND=Agg .venv/bin/python turkce/deney.py deneme-01
```

[Deney betiği](turkce/deney.py) kendi yerel MCP sunucusuna stdio üzerinden bağlanır. Bu örnek için yapay zekâ sağlayıcısı, API anahtarı veya AutoCAD kurulumu gerekmez. `deneme-01/offline` klasöründe çizimler, `reports` altında Excel ve CSV dosyaları, `calls` altında araç yanıtları, `proof.json` içinde kontrol sonuçları bulunur.

### İstemciye bağlama

Mevcut MCP yapılandırmanıza [örnek ayardaki](turkce/istemci.json) sunucu kaydını ekleyin. Komut ve çalışma klasörü yollarını kendi bilgisayarınıza göre değiştirin. Linux’ta komut yolu sanal ortamın `bin/acad-electrical-mcp` dosyasıdır. Varsayılan çevrimdışı arka uç `dxf` olarak kalabilir.

> ATOLYE.wdp dosyasını ae_project ile aç. ae_read ile iki sayfayı incele. ae_audit bulgularını göster. ae_report ile önce bom, sonra from_to raporlarını çıkar. Kaynak dosyaları değiştirme.

## Doğrulamanın kapsamı

- Linux’ta `--selftest` sunucu bağlantısını sınadı ve 89 araç listeledi. Araçların bir kısmı Windows ve açık bir AutoCAD oturumu gerektirir.
- Atölye örneğinde MCP dört DXF, dört koyu PNG ve üç PDF üretti. Dört görünüm yeniden okundu. Çizim doğrulamasında hata veya uyarı bulunmadı.
- Şema örneğinde iki sayfa, dört malzeme kalemi, yedi parça ve altı kablo bağlantısı doğrulandı. Buradaki WDP ve DXF girdileri sentetik eğitim örnekleridir.
- Windows kurucusu, gerçek COM oturumu, DWG dönüştürme ve fiziksel saha uygulaması bu Linux çalışmasında sınanmadı. PDF yazdırmadan önce sayfa ölçüsünü kontrol edin. Eğitim dosyaları mühendislik onayı taşımaz.

## Kaynak ve lisans

Özgün yazılım **[Dulaj-04 / Dulaj Wickramanayake](https://github.com/Dulaj-04/autocad-electrical-mcp)** tarafından geliştirilmiştir. [Temel commit](https://github.com/Dulaj-04/autocad-electrical-mcp/tree/7d573629fdf6a483791b81aa16d1bc84adbb48ce) · [MIT lisansı](LICENSE) · Copyright (c) 2026 Dulaj Wickramanayake.

Türkçe kurulum, eğitim girdileri, çıktı örnekleri ve ek test Ufuk Efe Kaya tarafından hazırlandı. Kaynak sunucu ve lisans metni korunmuştur. Bu bağımsız topluluk çalışması Autodesk tarafından yayımlanmamıştır. AutoCAD ve üretici lisansları bu depoya dahil değildir.

<details>
<summary>89 aracın teknik adları</summary>

**Çevrimdışı çizim, proje ve rapor araçları**

`ae_audit`, `ae_project`, `ae_read`, `ae_report`, `apply_changes`, `base_check`, `base_register`, `dialux_align`, `dialux_import`, `dialux_inspect`, `dxf_sanitize`, `export_circuit_lengths`, `export_package`, `export_quantities`, `floor_from_base`, `generate_views`, `get_preview_image`, `import_luminaire_list`, `inspect_drawing`, `intake_scan`, `lighting_schedule`, `list_devices`, `list_floors`, `load_summary`, `place_from_table`, `plan_add_input`, `plan_add_step`, `plan_approve`, `plan_approve_floor`, `plan_confirm_floor`, `plan_define`, `plan_devices`, `plan_impact`, `plan_next`, `plan_note`, `plan_provide_input`, `plan_resolve`, `plan_routes`, `plan_show`, `plan_templates`, `plan_update_step`, `prepare_floor_model`, `prepare_template`, `preview_changes`, `propose_lighting_grid`, `register_reference`, `set_circuit_assignment`, `sync_from_drawing`, `undo_last`, `validate_drawing`, `verify_placement`, `work_log`, `workbook_create`, `workbook_read`

**AutoCAD oturumu veya Windows gerektiren araçlar**

`acad_open`, `acad_run_command`, `acad_status`, `ae_capture_install`, `live_acceptance_run`, `live_add_polyline`, `live_add_text`, `live_adopt`, `live_assign`, `live_circuit_lengths`, `live_connect`, `live_delete`, `live_import_luminaires`, `live_inventory`, `live_list_devices`, `live_move`, `live_place`, `live_place_from_table`, `live_resync`, `live_route`, `live_sanitize`, `live_save`, `live_scan`, `live_selftest`, `live_set_mode`, `live_texts`, `live_undo`, `live_verify_placement`, `live_zoom`, `sch_check_commands`, `sch_detect`, `sch_modules`, `sch_probe`, `sch_read`, `sch_run_lisp`

[Parametreler ve ayrıntılar](docs/tools.md)

</details>
