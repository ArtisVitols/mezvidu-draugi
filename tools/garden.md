# Mežvidu sētas modeļi

[Grafikas izstrādes žurnāls (angļu valodā)](../DESIGN.md)

No repozitorija saknes ar Python 3.11

```sh
uv run --python 3.11 --with bpy==4.3.0 --with numpy==1.26.4 --with pillow==13.0.0 tools/garden.py
```

Skripts veido Blender ainu bez grafiskā loga. Katrai skaldnei UV ass seko garākajai malai. Blender BVH staru pārbaudes iekrāso virsotnes atbilstoši saules virzienam un tuvāko virsmu aizēnojumam. Mājiņas fasāde ir atsevišķa detaļa, ko spēle slēpj reizē ar jumtu. Dzirnavu spārnu lokālā rotācijas ass ir X.

`assets/garden/village.bin.gz` satur četras ģeometrijas secībā, kādā tās nolasa `js/summer.js`. Katrai vispirms divi uint32 skaitļi (virsotnes, indeksi), pēc tam 16 baiti katrai virsotnei (3 int16 koordinātas milimetros, 3 int8 normāles komponentes, 2 int16 UV × 1024, 3 uint8 sRGB krāsas komponentes), tad uint16 indeksi. Visi skaitļi ir little-endian. Ja pārlūks nevar atspiest datus, paliek sākotnējās mājiņas.

`cloud.webp` glabā tilpuma blīvuma un apgaismojuma projekciju. `grain.webp` un `moss.webp` ir atkārtojamas koka un sūnu faktūras.

Pēc izmaiņām palaist `tools/tests/garden.mjs` ar `LEVEL=lowest` un `LEVEL=high`. Norādot `SHOTS` ar esošas mapes ceļu, tests saglabā skatus no krustojuma, vārtiem, mājiņas un dzirnavām.

## Alejas

`tools/orchard.blend` satur rediģējamos bērza un ozola modeļus ar iekļautām faktūrām. Spēle katram kokam izmanto stumbra un lapotnes ģeometriju no `assets/garden/orchard.glb`. Koku izvietojumu nosaka `js/bloom.js`. Eksportējot pēc manuālas rediģēšanas, saglabā objektu nosaukumus BirchWood, BirchLeaves, OakWood, OakLeaves un viena koka abām daļām kopīgu lokālo sākumpunktu. Eksporta formāts ir glTF Binary (.glb).

`tools/orchard.py` no jauna ģenerē abus failus, aizstājot manuālos labojumus. Tam vajadzīga tā pati Python vide kā `tools/garden.py`.

## Koka mājiņa un pļava

Jaunais ārējais modelis un pļavas ziedi atrodas failā `tools/homestead.blend`. Pilnīgai ģenerēšanai izmanto Blender 5.3.1 no repozitorija saknes. Komanda pārraksta gan Blender avotu, gan spēles failu. Saglabā manuālos labojumus atsevišķā kopijā.

```sh
blender -b --factory-startup --python-exit-code 1 -P tools/homestead.py
```

Skripts aprēķina virsotņu apkārtnes aizēnojumu ar Blender staru pārbaudēm. Faktūrā koka šķiedra un akmens graudi aizņem atsevišķas joslas. Blender failā krāsas reizina mezgli, bet glTF modelī tās pašas krāsas atrodas atribūtā COLOR_0 līdzās pamatkrāsas faktūrai. Spēle ielādē `assets/garden/homestead.glb.gz`, izmanto vienu TimberCottage ģeometriju visām četrām mājiņām un Wildflowers ģeometriju puķu dobēm. Ja modelis nav pieejams, paliek iepriekšējās versijas fasāde un puķes. Mājiņas lokālā +X ass iet caur durvīm, kuru platums ir 1,2 m. Telpas izskatu un sadursmes pārvalda spēle.

### Mājiņas materiāli no 2.3.0

Blender modelī `tools/homestead.py` stiklam un lieveņa luktura stiklam rezervē neitrālu faktūras joslu (UV koordināta V = 0,982). Pēc glTF eksporta tā atrodas pie V = 0,018. Spēle to atlasa pēc V < 0,038 un atšķir vēso logu stiklu no siltā luktura pēc virsotnes krāsas. Mainot UV izklājumu, jāpārbauda arī `js/summer.js` un lieveņa tuvplāns `tools/tests/garden.mjs`.

`gardenSun` nosaka gan saules virzienu, gan koku, ēku un žogu projekciju uz zemes. Pārbaudot ēnas, apskati krustojumu, vārtus un mājiņu abos pārbaudes režīmos.
