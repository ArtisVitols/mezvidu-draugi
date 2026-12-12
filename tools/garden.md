# Mežvidu sētas modeļi

No repozitorija saknes ar Python 3.11

```sh
uv run --python 3.11 --with bpy==4.3.0 --with numpy==1.26.4 --with pillow==13.0.0 tools/garden.py
```

Skripts veido Blender ainu bez grafiskā loga. Katrai skaldnei UV ass seko garākajai malai. Blender BVH staru pārbaudes iekrāso virsotnes atbilstoši saules virzienam un tuvāko virsmu aizēnojumam. Mājiņas fasāde ir atsevišķa detaļa, ko spēle slēpj reizē ar jumtu. Dzirnavu spārnu lokālā rotācijas ass ir X.

`assets/garden/village.bin.gz` satur četras ģeometrijas secībā, kādā tās nolasa `js/summer.js`. Katrai vispirms divi uint32 skaitļi (virsotnes, indeksi), pēc tam 16 baiti katrai virsotnei (3 int16 koordinātas milimetros, 3 int8 normāles komponentes, 2 int16 UV × 1024, 3 uint8 sRGB krāsas komponentes), tad uint16 indeksi. Visi skaitļi ir little-endian. Ja pārlūks nevar atspiest datus, paliek sākotnējās mājiņas.

`cloud.webp` glabā tilpuma blīvuma un apgaismojuma projekciju. `grain.webp` un `moss.webp` ir atkārtojamas koka un sūnu faktūras.

Pēc izmaiņām palaist `tools/tests/garden.mjs` ar `LEVEL=lowest` un `LEVEL=high`. Norādot `SHOTS` ar esošas mapes ceļu, tests saglabā skatus no krustojuma, vārtiem, mājiņas un dzirnavām.
