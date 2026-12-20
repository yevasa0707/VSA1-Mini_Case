# VSA1-Mini_Case

# Fərdi Tətbiqi Portfolio və Mini-Case Layihəsi

**Fənn:** Verilənlərin Strukturu və Alqoritmlər-1  
**Mini-Case:** Variant A — Təcili Xəstəxana Müraciətlərinin Prioritet Sistemi  

## Layihə haqqında

Bu repozitoriya semestr ərzində öyrənilən verilənlər strukturları və alqoritmlər üzrə laboratoriya işlərini, həmçinin Variant A əsasında hazırlanmış Mini-Case layihəsini birləşdirir.

Layihənin əsas məqsədi xəstəxanaya daxil olan müraciətləri təciliyyət səviyyəsinə görə sıralamaq və ən yüksək prioritetli müraciətin ilk olaraq xidmət almasını təmin etməkdir.

Sistem müraciətlərin idarə olunması üçün Heap və Hash Table strukturlarından istifadə edir. Eyni prioritetə malik müraciətlərdə qeydiyyat ardıcıllığı qorunur.

## Layihənin məqsədi

- Müraciətləri təciliyyət səviyyəsinə görə prioritetləşdirmək.
- Ən yüksək prioritetli müraciəti sürətli şəkildə seçmək.
- Eyni prioritetli müraciətlərdə əvvəl qeydiyyatdan keçənə üstünlük vermək.
- FIN nömrəsinə əsasən müraciət tarixçəsini saxlamaq.
- Müxtəlif verilənlər strukturlarının performansını müqayisə etmək.
- Alqoritmlərin nəzəri mürəkkəbliyini praktiki testlərlə yoxlamaq.

## İstifadə olunan verilənlər strukturları

| Struktur | İstifadə məqsədi |
|---|---|
| Min Heap | Ən yüksək prioritetli müraciəti seçmək |
| Hash Table — Separate Chaining | FIN nömrəsinə görə müraciət tarixçəsini saxlamaq |
| Sorted Array Queue | Heap ilə müqayisə üçün alternativ prioritet növbə |

## Mini-Case — Variant A

### Təcili Xəstəxana Müraciətlərinin Prioritet Sistemi

Bu sistem xəstəxanaya daxil olan müraciətlərin təciliyyət səviyyəsinə görə idarə olunması üçün hazırlanmışdır.

Hər müraciət aşağıdakı məlumatları saxlayır:

- FIN nömrəsi
- Təciliyyət səviyyəsi
- Qeydiyyat sıra nömrəsi

Təciliyyət səviyyəsi yüksək olan müraciət daha əvvəl xidmət alır. Əgər iki müraciətin təciliyyət səviyyəsi eynidirsə, daha əvvəl qeydiyyatdan keçən müraciət seçilir.

### Əsas funksiyalar

- `register()` — yeni müraciəti sistemə əlavə edir.
- `serve_next()` — növbədəki ən yüksək prioritetli müraciəti seçir.
- `history()` — FIN nömrəsinə əsasən müraciət tarixçəsini göstərir.
- `pending_count()` — xidmət gözləyən müraciətlərin sayını qaytarır.

### Alqoritmlərin mürəkkəbliyi

| Əməliyyat | Zaman mürəkkəbliyi |
|---|---|
| Heap-ə müraciət əlavə etmək | O(log N) |
| Heap-dən müraciət çıxarmaq | O(log N) |
| Heap-in ən üst elementinə baxmaq | O(1) |
| Hash Table axtarışı | Orta halda O(1) |
| Hash Table-a əlavə etmək | Orta halda O(1) |

Hash Table əməliyyatlarının ən pis hal mürəkkəbliyi O(N) ola bilər.

## Testlər

Testlər sistemin düzgün işləməsini yoxlamaq üçün hazırlanmışdır.

Yoxlanılan hallar:

- Boş sistem
- Tək müraciətin qeydiyyatı
- Prioritetə görə seçim
- Eyni prioritetdə qeydiyyat ardıcıllığı
- Eyni FIN nömrəsi ilə təkrar müraciətlər
- Çoxsaylı müraciətlərin düzgün xidmət alması

## Performans müqayisəsi

Heap və Sorted Array Queue strukturları müxtəlif sayda müraciətlər üzərində müqayisə edilir.

Benchmark zamanı:

- 1000 müraciət
- 10000 müraciət
- 100000 müraciət

üzərində əlavə etmə və xidmət göstərmə əməliyyatlarının icra müddəti ölçülür.

Nəticələr `results/` qovluğunda saxlanılır.


## Nəticə

Layihə verilənlər strukturlarının praktiki istifadəsini göstərir. Heap prioritetli müraciətlərin idarə olunması üçün, Hash Table isə FIN nömrəsinə əsasən məlumatların saxlanması üçün istifadə edilmişdir.

Layihə nəticəsində müxtəlif strukturların iş prinsipləri, zaman mürəkkəbliyi və real məsələlərdə tətbiqi araşdırılmışdır.
