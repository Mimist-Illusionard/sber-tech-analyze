# Исследовательские результаты

1. Pangolin DB 8.3.0 — переход на ядро PostgreSQL 18.3, инструменты Tuner и Installer. Отдельно проверять матрицы редакций.
2. Kintsugi — диагностика; DB Advisor опционален. Не обещать точность ИИ.
3. GraDeLy — управляемая репликация с графом, capture/apply, позициями Kafka; Debezium является альтернативой только в комплекте с необходимыми sink-инструментами.
4. DataGrid и Grid Center — хранение/вычисления и отдельное администрирование. Ignite уже поддерживает persistence и распределенные вычисления.
5. CopyWala 1.3.1 поддерживает Qdrant/Vector DB; прежнее описание только для PostgreSQL неполно. Утилита в комплекте Pangolin и отдельная поставка CopyWala не равнозначны.
6. OLAP Analytics 1.8.3 содержит OLAP, MDXK, SBOS, DTMS. Отдельный DataMarts DMS не объединять с DTMS без доказательств.
7. Distributed DB использует query-driven моделирование и Cassandra-подобные механизмы; точный upstream не установлен.
8. О.К.Е.А.Н. — MySQL-протокол, Paxos и HTAP по заявлению вендора; Ocean DB пока отдельный ID.
9. Radish RDH и RDSH: идентичность не установлена. Search — OpenSearch-стек, Index Search — прикладная индексация с зависимостью SRHX.
10. Persistence — библиотеки прикладной репликации Hibernate, не новый ORM; Application Sharding — прикладной уровень; Archiving — передача в аналитический контур. Data Tools и APLJ найдены в смежных руководствах.

Подробные основания и ограничения приведены в карточках и реестре утверждений.
