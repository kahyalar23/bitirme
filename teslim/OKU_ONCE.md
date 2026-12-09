# A1 dispozisyon ön çalışması — önce okuyun

**Durum: Taslak, eksik kapsamlı ve bağımsız statik kontrolden geçmemiştir.** Bu dosyalar uygulama, imalat, mesnet kararı veya analiz modeli olarak kullanılmamalıdır. PDF'den görülebilen bilgilerin bir kısmı yeniden çizilmiştir; tüm elemanların ve birleşimlerin aktarıldığı veya çizimlerde hata bulunmadığı iddia edilmemektedir. Kesin proje için kaynak model ve yetkin mühendis/danışman kontrolü gereklidir.

## Dosyalar

Tüm çizimlerin kendisi **DWG (AutoCAD 2000 / AC1015)** biçimindedir; model birimi mm'dir. `A1_Onizleme_Taslak.pdf` yalnızca bunları hızlı görmek için hazırlanmış ek önizlemedir.

| DWG | İçerik | Kapsamın sınırı |
|---|---|---|
| `00_A1_Bos_Sablon.dwg` | 841 × 594 mm yatay A1 yerleşim, çerçeve, boş antet, not ve revizyon bölümleri | Model alanı boştur. |
| `D01_Aks_Kolon.dwg` | Ana akslar, ölçü zincirleri ve 16 ana kolonun sembolik yerleşimi | Yardımcı kolonlar, taban plakaları ve ankrajlar yok. |
| `D02_Ana_Katlar.dwg` | +105.600, +111.250 ve +116.050 ana aks kirişleri; +105.600'den seçilmiş P1 alt sistemi | Üçü de tam kat planı değildir; yalnız P1 bölgesinde bir kısım tali kiriş ve yatay çapraz gösterilir. |
| `D03_SA_D_SA_C.dwg` | SA-D ve SA-C aks görünüşlerinin ana çerçeve şemaları | Düşey çaprazlar fiziksel birleşim geometrisi değil, şematik izdüşümdür. |
| `D04_SA_B_SA_A.dwg` | SA-B ve SA-A aks görünüşlerinin ana çerçeve şemaları | Düşey çaprazlar fiziksel birleşim geometrisi değil, şematik izdüşümdür. |
| `D05_SA_1_SA_2.dwg` | SA-1 ve SA-2 aks görünüşlerinin ana çerçeve şemaları | Tali elemanlar, ekipmanlar ve konsollar aktarılmadı. |
| `D06_SA_3_SA_4.dwg` | SA-3 ve SA-4 aks görünüşlerinin ana çerçeve şemaları | Yerel +108.350 platformu ve konsollar dahil değil. |
| `D07_Ara_Ust_Katlar.dwg` | Ara ve kule katlarında SA-1–SA-2 arası ana aks kirişlerinin özeti | Tam kat planı değildir; boşluklar, tali kirişler, çaprazlar ve yerel platformlar yok. |
| `D08_Baglanti_Izdusum_Kartlari.dwg` | Kaynaktan okunabilen iki yatay bağlantı izdüşümü ve ölçüleri | İmalat detayı değildir; fiziksel birleşim noktaları ve kotları belirlenmedi. |

## Kritik kaynak çelişkisi: +100.300

- `Paftalar_1.pdf` **s.2**: `PLAN B.O.BP.EL.+100.300` — taban plakası **altı** olarak okunur.
- Aynı PDF **s.14–17**: `T.O.BP.EL.+100.300` — taban plakası **üstü** olarak okunur. Ders notu da üst kota işaret eder.

Aynı sayısal kotun plakanın iki ayrı yüzü için kullanılması, mevcut belgelerle açıklığa kavuşturulamadı. Bu nedenle görünüşlerde `+100.300 *` yalnızca **sayısal karşılaştırma başlangıcı** olarak gösterilmiştir; hangi yüz olduğu seçilmemiştir. Plaka kalınlığını ve doğru kotu proje müellifinden doğrulamadan temel/ankraj/model kotu tanımlamayın. +100.300 ile +135.600 arasındaki sayısal fark 35.300 m'dir; bu tek başına plakaya ait fiziksel yükseklik tanımı değildir.

## Okuma ve koordinasyon notları

- Kaynak planın ana aksları: SA-1–SA-2 **3650**, SA-2–SA-3 **3350**, SA-3–SA-4 **7000**; toplam **14000 mm**. SA-D–SA-C **7000**, SA-C–SA-B **7000**, SA-B–SA-A **6000**; toplam **20000 mm**. D01'de SA-1/SA-D orijin, +X doğu ve +Y kuzey yönündedir.
- Kat kotları kaynakta `T.O.S.` (çelik üst yüzü) olarak verilir. T.O.S. **fiziksel çapraz bağlantı, cıvata veya guse kotu anlamına gelmez**. D03/D04'teki kesikli çaprazlar, yatay konumun anlaşılması için T.O.S. çizgilerine yansıtılmıştır; gerçek uç ofseti ve birleşim kotları çizilmemiştir.
- Kaynak düşey görünüşte SA-1–SA-2 çaprazlarının kiriş üzerindeki yatay izdüşüm ölçüleri **1225 / 1200 / 1225 mm**'dir. D02'deki P1 plan parçasında IPE200 ara aks aralıkları ise **1215 / 1220 / 1215 mm**'dir. Bunlar farklı eleman/konumlara ait ölçülerdir ve birbirinin yerine kullanılmamalıdır.
- Kolon kesit işaretleri yönü gösteren **sembollerdir**, gerçek başlık/gövde kalınlığı veya ankraj detayları değildir. `(F)` ve `(FP)` kaynakta görülen eklerdir; kesin proje notları ve revizyonlarıyla anlamları kontrol edilmelidir.
- Birden çok plan/görünüş içeren dosyalarda çizimler sunum amacıyla model alanında **yan yana kaydırılmış iki boyutlu görünümlerdir**. Birlikte gerçek 3B koordinat sistemi, çubuk modeli veya analiz için doğrudan DXF kaynağı oluşturmazlar.
- Ölçülendirme çizgileri ve rakamları düzenlenebilir CAD çizgi/yazı öğeleridir; **ilişkili (associative) DIMENSION nesnesi değildir**. Geometri değişirse ölçü yazıları ayrıca güncellenmelidir.
- Kullanılan PDF'de bazı bölgelerde `002 / HOLD` işareti görünmektedir; bunların mevcut geçerlilik ve revizyon durumu ayrıca sorulmalıdır.

## Tamamlamak için gerekenler

1. +100.300'ün plaka üstü mü altı mı olduğu ve ilgili taban plakası kalınlığı / doğru kot teyidi.
2. Varsa güncel kaynak **DWG, IFC veya Tekla 3B model** ve pafta/revizyon listesi.
3. Güncel **ankraj, mesnet ve birleşim detayları**; bağlantı kotları, guse, bulon/kaynak, ofset ve uç serbestliği kararları.
4. Katlara özgü tüm tali kirişler, yatay çaprazlar, boşluklar, merdiven/konsollar ve ekipman mesnet/yük bilgilerinin kontrolü.
5. Malzeme ve yük verileri, hesap/model karşılaştırması, kolon kesit değişim/ek kotları ve yetkin mühendis veya proje danışmanının kontrolü.

## Açma ve çıktı

DWG'yi AutoCAD veya uyumlu bir CAD programında açın. **`Layout1`** sekmesi A1 yatay kâğıt ve antedi içerir; model alanındaki geometri mm birimindedir. Dolu taslaklarda görünüm pencerelerinin ölçekleri antette yazılıdır; boş şablonda model alanı ve görüntü penceresi yoktur. Şablona çizim eklendiğinde Layout1 üzerinde yeni bir görüntü penceresi oluşturup ölçeği ayarlayın. Yazdırırken A1 seçin, **yerleşimi 1:1** yazdırın ve plot önizlemesinde ölçüyü kontrol edin. Arial yoksa CAD yazı tipi eşlemesi gerekebilir.

Dosyalar DWG olarak yazılmış, ikinci bir okuyucuyla DXF'e dönüştürülüp temel CAD bütünlüğü, A1 boyutu, görünüm ölçekleri ve seçili aks/kot değerleri otomatik kontrol edilmiştir. Bu kontroller **mühendislik doğrulaması veya AutoCAD sürüm uyumluluğu garantisi değildir**.
