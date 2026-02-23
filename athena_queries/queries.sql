-- ========================================
-- CONSULTAS ATHENA PARA ANÁLISE DE DADOS
-- ========================================

-- 1. CRIAR TABELA EXTERNA NO ATHENA
-- Execute esta query primeiro para estruturar os dados do S3

CREATE EXTERNAL TABLE IF NOT EXISTS sensor_data (
    sensor_id STRING,
    timestamp STRING,
    temperature DOUBLE,
    humidity DOUBLE,
    pressure DOUBLE,
    location STRING,
    status STRING,
    battery_level DOUBLE,
    signal_strength INT,
    temp_category STRING,
    alerts ARRAY<STRING>,
    has_alerts BOOLEAN,
    processed_at STRING,
    processing_status STRING
)
PARTITIONED BY (
    year STRING,
    month STRING,
    day STRING,
    hour STRING
)
STORED AS JSON
LOCATION 's3://sensor-data-pipeline-bucket/sensor_data/'
TBLPROPERTIES (
    'classification' = 'json',
    'compressionType' = 'gzip',
    'typeOfData' = 'file'
);


-- ==========================================
-- ANÁLISES E QUERIES
-- ==========================================

-- 2. TEMPERATURA MÉDIA POR SENSOR (ÚLTIMA HORA)
SELECT 
    sensor_id,
    location,
    COUNT(*) as total_readings,
    ROUND(AVG(temperature), 2) as avg_temperature,
    ROUND(MIN(temperature), 2) as min_temperature,
    ROUND(MAX(temperature), 2) as max_temperature,
    ROUND(AVG(humidity), 2) as avg_humidity
FROM sensor_data
WHERE year = SUBSTRING(CAST(CURRENT_DATE AS VARCHAR), 1, 4)
    AND month = LPAD(CAST(MONTH(CURRENT_DATE) AS VARCHAR), 2, '0')
    AND day = LPAD(CAST(DAY(CURRENT_DATE) AS VARCHAR), 2, '0')
    AND hour >= LPAD(CAST(HOUR(CURRENT_TIMESTAMP) - 1 AS VARCHAR), 2, '0')
GROUP BY sensor_id, location
ORDER BY avg_temperature DESC;


-- 3. SENSORES COM ALERTAS
SELECT 
    sensor_id,
    location,
    timestamp,
    temperature,
    humidity,
    status,
    alerts,
    processed_at
FROM sensor_data
WHERE has_alerts = true
ORDER BY timestamp DESC
LIMIT 100;


-- 4. DISTRIBUIÇÃO DE STATUS
SELECT 
    status,
    COUNT(*) as count,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) as percentage
FROM sensor_data
WHERE year = SUBSTRING(CAST(CURRENT_DATE AS VARCHAR), 1, 4)
GROUP BY status;


-- 5. TENDÊNCIA DE TEMPERATURA POR HORA
SELECT 
    hour,
    COUNT(*) as readings,
    ROUND(AVG(temperature), 2) as avg_temp,
    ROUND(MAX(temperature), 2) as max_temp,
    ROUND(MIN(temperature), 2) as min_temp
FROM sensor_data
WHERE year = SUBSTRING(CAST(CURRENT_DATE AS VARCHAR), 1, 4)
    AND month = LPAD(CAST(MONTH(CURRENT_DATE) AS VARCHAR), 2, '0')
    AND day = LPAD(CAST(DAY(CURRENT_DATE) AS VARCHAR), 2, '0')
GROUP BY hour
ORDER BY hour;


-- 6. ANÁLISE DE UMIDADE POR LOCAL
SELECT 
    location,
    COUNT(*) as total_readings,
    ROUND(AVG(humidity), 2) as avg_humidity,
    ROUND(STDDEV_POP(humidity), 2) as stddev_humidity,
    ROUND(MAX(humidity), 2) as max_humidity,
    ROUND(MIN(humidity), 2) as min_humidity,
    COUNT_IF(humidity > 80) as high_humidity_readings
FROM sensor_data
WHERE year = SUBSTRING(CAST(CURRENT_DATE AS VARCHAR), 1, 4)
GROUP BY location
ORDER BY avg_humidity DESC;


-- 7. SENSORES COM BATERIA BAIXA
SELECT 
    sensor_id,
    location,
    battery_level,
    signal_strength,
    timestamp,
    COUNT(*) OVER (PARTITION BY sensor_id ORDER BY timestamp ROWS BETWEEN 9 PRECEDING AND CURRENT ROW) as recent_readings
FROM sensor_data
WHERE battery_level < 30
ORDER BY timestamp DESC
LIMIT 50;


-- 8. TIPOS DE ALERTA POR DIA
SELECT 
    year,
    month,
    day,
    CAST(exploded_alert AS VARCHAR) as alert_type,
    COUNT(*) as occurrences
FROM sensor_data
CROSS JOIN UNNEST(alerts) AS t(exploded_alert)
GROUP BY year, month, day, exploded_alert
ORDER BY year DESC, month DESC, day DESC, occurrences DESC;


-- 9. COMPARAÇÃO ENTRE PERÍODOS
SELECT 
    hour,
    ROUND(AVG(temperature), 2) as avg_temp,
    ROUND(AVG(humidity), 2) as avg_humidity,
    COUNT(*) as readings,
    COUNT_IF(status = 'CRITICAL') as critical_count
FROM sensor_data
WHERE year = SUBSTRING(CAST(CURRENT_DATE AS VARCHAR), 1, 4)
    AND month = LPAD(CAST(MONTH(CURRENT_DATE) AS VARCHAR), 2, '0')
GROUP BY hour
ORDER BY hour;


-- 10. SENSORES COM DESEMPENHO CRÍTICO (SCORE)
SELECT 
    sensor_id,
    location,
    ROUND(AVG(temperature), 2) as avg_temp,
    ROUND(AVG(humidity), 2) as avg_humidity,
    COUNT_IF(status = 'CRITICAL') as critical_readings,
    COUNT_IF(has_alerts = true) as alert_readings,
    COUNT(*) as total_readings,
    ROUND(100.0 * COUNT_IF(has_alerts = true) / COUNT(*), 2) as alert_percentage,
    ROUND(AVG(battery_level), 1) as avg_battery
FROM sensor_data
WHERE year = SUBSTRING(CAST(CURRENT_DATE AS VARCHAR), 1, 4)
GROUP BY sensor_id, location
HAVING COUNT_IF(has_alerts = true) > COUNT(*) * 0.1  -- Mais de 10% com alertas
ORDER BY alert_percentage DESC;
