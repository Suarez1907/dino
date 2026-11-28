# Minik Hayvanat Bahçesi

Çocuklar için hazırlanan bu 3B bakım oyununda küçük bir bakıcı yardımcısı, Blender’da modellenmiş hayvan dostlarını ziyaret eder ve her biri için doğru yemi bulur. Ana uygulama Godot 4.7.2 ile çalışır; ilerleme cihazda saklanır.

## Oyunda neler var?

- Altı yaşam alanına dağılmış 30 farklı hayvan: Savana, Yağmur Ormanı, Kutup, Sulak Alan, Orman ve Çiftlik. Her alanda beş hayvan bulunur.
- Blender’da üretilmiş 30 ayrı hayvan modeli ve çocuk bakıcı karakteri. Modeller GLB olarak Godot ve isteğe bağlı web önizlemesinde kullanılır.
- Hayvan seçimi, kısa Türkçe bilgiler, uygun yem seçimi ve besleme tepkisi.
- İlk doğru ikramda 10, sonraki doğru ikramlarda 3 iyilik puanı; yanlış yem puan kazandırmaz.
- Bakıcı defteri ve `user://` altında yerel ilerleme kaydı.

## Godot oyununu çalıştırma

Godot 4.7 veya uyumlu bir Godot 4 sürümüyle projeyi açın:

```bash
godot --path godot
```

Godot editöründe `godot/project.godot` dosyasını açıp **F6/F5** ile ana sahneyi çalıştırabilirsiniz. Sahne `godot/scenes/main.tscn`, oyun denetleyicisi `godot/scripts/zoo_game.gd` konumundadır.

Başsız doğrulama:

```bash
godot --headless --path godot --editor --quit
godot --headless --path godot --quit-after 180
```

## Blender modelleri

Blender 4.0.2 ile bütün hayvanları, çocuk karakterini, düzenlenebilir sahneyi ve görsel atlası yeniden üretin:

```bash
blender --background --python blender/zoo_pack.py
```

Betik katalogdan 30 hayvanı oluşturur; `.glb` modellerini `web/public/models/animals/` ve `godot/assets/models/zoo/` klasörlerine, Godot kataloğunu `godot/data/animals.json` konumuna yazar. Düzenlenebilir Blender sahnesi `blender/output/minik_hayvanat_bahcesi.blend`, model atlası `blender/output/hayvanlar_onizleme.png` konumundadır.

Tür adları, yaşam alanları ve doğru yem bilgileri `web/src/animals.json` dosyasındaki ortak katalogdan gelir.

## Test ve isteğe bağlı web önizlemesi

Katalog, GLB dosyaları ve besleme puanları testleri:

```bash
cd web
npm ci
npm test
npm run build
```

Tarayıcı önizlemesini çalıştırmak için `npm run dev` komutunu kullanın; yerel adres `http://127.0.0.1:47321` olur. Ana oyun istemcisi web değil, Godot uygulamasıdır.

## Android

Android APK dışa aktarımı `godot/export_presets.cfg` içindeki **Android** önayarıyla yapılandırılmıştır. Yerel APK derlemesi için Godot dışa aktarma şablonları, Android SDK/build-tools ve Java gerekir. Bu çalışma ortamında Android SDK bulunmadığı için APK üretilmedi; Godot projesi ve başsız açılış testi doğrulandı.
