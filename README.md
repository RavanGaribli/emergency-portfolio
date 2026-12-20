Fərdi Tətbiqi Portfolio və Mini-Case: Şəhər Təcili Yardım və Prioritet İdarəetmə Sistemi (Variant A)

Müəllif: Revan Qəribli | Kurs/Qrup: Kom24c | Tarix: 20.12.2026

Layihə iki hissədən ibarətdir: sıfırdan yazılmış DoublyLinkedQueue (I Hissə) və iki fərqli məlumat strukturu kombinasiyası ilə təcili yardım sistemi (II Hissə). Heç bir yerdə heapq, sort() və ya collections.deque istifadə olunmayıb (yalnız testlərdə referans sıralama üçün sorted() işlədilir).

1. Problem Analizi və Struktur Seçimi

Problem. Hər müraciət fin (str), severity (1-10) və arrival_time (float) ilə gəlir. Sistem üç əməliyyatı dəstəkləməlidir:

submit: yeni müraciəti qeydə al;
admit_next: ən yüksək severity-li (eyni olarsa ən erkən gələn) xəstəni qəbul et;
history_by_fin: konkret FİN üzrə bütün müraciətləri qaytar.

Eyni severity və eyni arrival_time olarsa, daxil olma sıra nömrəsi (seq) əlavə tie-breaker kimi işləyir.

Seçilən kombinasiyalar.

Kombinasiya	Prioritet strukturu	Tarixçə strukturu
1. HeapHashEmergencySystem	Binary Max-Heap	Open Addressing Hash Table (linear probing)
2. SortedArrayEmergencySystem	Sıralı massiv (ikili axtarışla insert, pop())	Xətti axtarış

Time-space trade-off əsaslandırması.

Zaman: Heap hər iki prioritet əməliyyatını (submit, admit_next) O(log n)-də həll edir. Sıralı massivdə admit_next O(1)-dir, amma submit elementləri sürüşdürdüyü üçün O(n)-dir. Heap+Hash yanaşmasında submit ilə admit_next balanslıdır və ikisi də böyük N-də stabil qalır.
Tarixçə: Hash cədvəli history_by_fin-i orta hesabla O(1 + k)-ə endirir (k = həmin FİN-in müraciət sayı). Sıralı massiv variantında isə hər sorğu bütün jurnalı gəzdiyi üçün Θ(n)-dir. Real sistemdə (xəstə tarixçəsi tez-tez sorğulanır) bu fərq həlledicidir.
Yaddaş: Hash cədvəli əlavə yaddaş tələb edir. Yük əmsalı ≤ 0.5 saxlanıldığı üçün slot sayı təxminən 2-4 dəfə artıq olur, ümumi yaddaş yenə Θ(n)-dir, sadəcə sabit əmsal böyükdür. Biz əlavə yaddaşı (~2-4× slot) sürətli tarixçə sorğusu üçün qurban veririk.
Dürüst qeyd: Kiçik/orta N-də sıralı massivin submit-i praktikada rəqabətli ola bilər, çünki list.insert C səviyyəsində sürətli memmove edir. Heap+Hash-in üstünlüyü N böyüdükcə və history_by_fin sorğuları çoxaldıqca aydın görünür.
2. Mənbə Kodu və Qovluq Strukturu
emergency-portfolio/
├── linear_queue.py        # I Hissə: DoublyLinkedQueue
├── emergency_system.py    # II Hissə: Heap+Hash və SortedArray sistemləri
├── tests_edge_cases.py    # Edge-case testləri (unittest)
├── benchmark.py           # Zaman ölçmə + benchmark_chart.png
├── benchmark_chart.png    # Benchmark qrafiki
├── requirements.txt       # matplotlib
├── .gitignore
└── README.md

İşlətmə təlimatı (Python 3.8+; Windows-da python tanınmırsa py yazın):

bash
# 1) Asılılığı qur (yalnız qrafik üçün)
pip install -r requirements.txt

# 2) Testləri işə sal
python tests_edge_cases.py

# 3) Benchmark və qrafik (benchmark_chart.png yaranır)
python benchmark.py

benchmark.py hər mərhələ üçün 20 saniyəlik vaxt limiti tətbiq edir (PHASE_TIME_LIMIT). SortedArrayEmergencySystem limiti aşarsa, proqram dayanır, vaxtı ekstrapolyasiya ilə təxmin edir və nəticəni * ilə işarələyir. Mənim ölçmələrimdə limit aşılmadı, ona görə 4.2 cədvəlindəki bütün dəyərlər real ölçmədir.

3. Test Halları

Testlər DoublyLinkedQueue üçün və hər iki təcili yardım sistemi üçün eyni ssenarilərlə işləyir (python tests_edge_cases.py). Nəticə: Ran 27 tests ... OK.

№	Ssenari	Yoxlanılan davranış
1	Boş struktur	admit_next/peek/dequeue → IndexError; len == 0; boş tarixçə []
2	Tək element	Əlavə → peek → çıxarma → boşalma; boşaldıqdan sonra yenidən istifadə
3	Təkrarlanan açarlar	Eyni FİN-lə 3 fərqli müraciət: tarixçə 3 qeyd, düzgün qəbul sırası, qəbuldan sonra da tarixçə qorunur
4	Sıfır/sərhəd prioritet və bərabərlik	severity 0, 11, -1, float, bool, str → ValueError; 1 və 10 etibarlı; eyni severity-də erkən vaxt üstün; eyni severity+vaxt → FIFO (seq)
5	Artıq sıralanmış giriş	Prioritet azalan sırada daxil edilir → qəbul sırası dəyişmir
6	Tərs sıralanmış giriş	Prioritet artan sırada daxil edilir → qəbul tam tərsinə çevrilir
+	Əlavə: təsadüfi 500 müraciət	Nəticə sorted() ilə hesablanmış referans sıra ilə üst-üstə düşür
4. Nəzəri və Empirik Analiz
4.1 Nəzəri mürəkkəblik cədvəli

O = ən pis hal, Ω = ən yaxşı hal, Θ = tipik/orta hal üçün sıx hədd (ən pis və ən yaxşı hal üst-üstə düşmürsə, Θ tipik giriş üçün verilir).

DoublyLinkedQueue

Əməliyyat	O	Ω	Θ
enqueue	O(1)	Ω(1)	Θ(1)
dequeue	O(1)	Ω(1)	Θ(1)
peek	O(1)	Ω(1)	Θ(1)
is_empty	O(1)	Ω(1)	Θ(1)
__len__	O(1)	Ω(1)	Θ(1)

HeapHashEmergencySystem

Əməliyyat	O	Ω	Θ
submit	O(log n) (rehash amortizə O(1); ən pis hash toqquşması O(n))	Ω(1)	Θ(1)-Θ(log n)
admit_next	O(log n)	Ω(1)	Θ(log n)
history_by_fin	O(n) (kütləvi toqquşma)	Ω(1)	Θ(1 + k)

SortedArrayEmergencySystem

Əməliyyat	O	Ω	Θ
submit	O(n)	Ω(log n) (ikili axtarış, sonda insert)	Θ(n)
admit_next	O(1)	Ω(1)	Θ(1)
history_by_fin	O(n)	Ω(n) (bütün jurnal gəzilir)	Θ(n)

Yaddaş: hər iki sistem Θ(n); Heap+Hash əlavə hash slotları səbəbindən daha böyük sabit əmsala malikdir.

4.2 Empirik nəticələr

submit/admit_next: N əməliyyatın ümumi vaxtı (ms). history_by_fin: 100 sorğunun ümumi vaxtı (ms). Ölçmələr time.perf_counter() ilə, python benchmark.py işlədilərək aparılıb. Rəqəmlər kompüterdən və həmin andakı yükdən asılı olaraq dəyişə bilər.

N	Sistem	submit (ms)	admit_next (ms)	history_by_fin (ms)
1 000	HeapHash	3.94	2.77	0.22
1 000	SortedArray	4.13	0.20	3.49
10 000	HeapHash	37.34	36.96	0.41
10 000	SortedArray	47.24	1.59	33.33
100 000	HeapHash	401.67	614.95	0.19
100 000	SortedArray	1 245.17	26.48	344.81

Benchmark qrafiki

Şərh: history_by_fin-də HeapHash demək olar ki, sabit qalır (0.22 → 0.19 ms), SortedArray isə N ilə təxminən xətti artır (3.49 → 344.81 ms). Bu, hash cədvəlinin O(1 + k) ilə xətti axtarışın Θ(n) fərqini göstərir. submit-də N = 100 000-də HeapHash təxminən 3 dəfə sürətlidir (401.67 ms ilə 1 245.17 ms), kiçik N-də isə fərq azdır, çünki list.insert C səviyyəsində sürətli köçürmə edir. admit_next-də SortedArray daha sürətlidir (26.48 ms ilə 614.95 ms), çünki sondan pop() O(1)-dir, heap-də isə hər çıxarma O(log n) sift-down tələb edir. Bu, trade-off-un dürüst tərəfidir: Heap+Hash ümumi balansda və tarixçə sorğularında üstündür, sıralı massiv isə yalnız admit_next-də qalibdir.

5. Texniki Refleksiya və AI Şəffaflıq Bəyanatı
5.1 Əsas məhdudiyyətlər və mümkün bug-lar
Silmə/ləğv yoxdur: Müraciəti ləğv etmək və ya severity-ni yeniləmək dəstəklənmir. Heap-də bu əməliyyat üçün decrease/increase-key və element indeksi izləmək lazımdır.
Hash cədvəli yalnız artır: Silmə olmadığı üçün tombstone yoxdur. Silmə əlavə olunarsa, linear probing-də tombstone və ya backward-shift deletion vacibdir.
Linear probing klasterləşməsi: Pis hash paylanmasında zəncirlər uzanır və history_by_fin O(n)-ə yaxınlaşır. Yük əmsalı 0.5-də saxlanılaraq risk azaldılıb.
Float müqayisəsi: arrival_time bərabərliyi float dəqiqliyindən asılıdır. seq tie-breaker determinizmi qoruyur.
Thread-safety yoxdur: Paralel çağırışlar üçün kilid mexanizmi əlavə edilməlidir.
FİN formatı yoxlanmır: Yalnız boş olmayan string tələb olunur (real FİN-in 7 simvol uzunluğu və əlifba qaydası yoxlanılmır).
Yaddaşda saxlama: Bütün tarixçə RAM-dadır; proses bağlananda itir.
5.2 N > 10^7 üçün optimallaşdırma
Disk/DB indeksi: Tarixçəni RDBMS-də fin üzərində B-Tree/B+Tree indeksi ilə saxlamaq (və ya LSM-tree əsaslı mühərrik); RAM-da yalnız aktiv növbə qalır.
Prioritet növbəsi üçün: severity yalnız 10 dəyər aldığı üçün hər severity üçün ayrıca FIFO növbə (bucket queue) saxlamaq submit və admit_next-i O(1)-ə endirə bilər (arrival_time təxminən monoton gəldiyi halda).
Distributed queue: Sorğuları FİN hash-inə və ya rayona görə shard-lara bölmək; Kafka (təkrar emal/log), Redis Sorted Set və ya PostgreSQL ilə.
Yaddaş effektivliyi: Cache-friendly d-ary heap, __slots__/struct massivləri, soyuq (arxivlənmiş) tarixçənin sıxılmış formatda saxlanması.
Ölçmə: Real yükdə p95/p99 gecikmələrini izləmək və benchmark-ı real paylanma ilə təkrarlamaq.
5.3 AI İstifadə Bəyanatı

Bu layihədə Claude (Anthropic) süni intellekt köməkçisindən 20.12.2026 tarixində istifadə olunub.

AI-dan istifadə məqsədləri: layihə strukturunun planlaşdırılması, kod qaralamasının hazırlanması, test ssenarilərinin təklif edilməsi və README mətninin Azərbaycan dilində tərtibi.

Mənim şəxsi töhfəm: kodu oxudum, testləri və benchmark-ı VS Code-da öz kompüterimdə işlədib nəticələri yoxladım, benchmark nəticələrini 4.2-ci bölmədəki cədvələ köçürdüm və qrafiki yaratdım, kodu GitHub-a yüklədim.

Məsuliyyət: Təqdim olunan kodun, nəticələrin və izahların düzgünlüyünə görə məsuliyyəti mən daşıyıram. AI çıxışlarını sorğu və yoxlama olmadan qəbul etməmişəm.

İmza: Revan Qəribli | Tarix: 20.12.2026
