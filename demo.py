from emergency_system import HeapHashEmergencySystem

sistem = HeapHashEmergencySystem()
sistem.submit("AAA0001", 5, 10.0)
sistem.submit("BBB0002", 9, 20.0)
sistem.submit("CCC0003", 5, 5.0)
sistem.submit("DDD0004", 9, 15.0)
sistem.submit("AAA0001", 10, 30.0)   # eyni FİN, ikinci müraciət

print("Qəbul sırası:")
while not sistem.is_empty():
    r = sistem.admit_next()
    print(f"  {r.fin}  severity={r.severity}  vaxt={r.arrival_time}")

print("\nAAA0001 tarixçəsi:")
for r in sistem.history_by_fin("AAA0001"):
    print(f"  severity={r.severity}  vaxt={r.arrival_time}  status={r.status}")