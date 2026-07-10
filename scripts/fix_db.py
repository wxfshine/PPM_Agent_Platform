import pymysql

conn = pymysql.connect(host='localhost', user='root', password='wxf123', database='ppm_platform')
cursor = conn.cursor()

try:
    # 修复 project_email_config 表
    print("Fixing project_email_config...")
    
    cursor.execute("SHOW COLUMNS FROM project_email_config LIKE 'created_by'")
    has_created_by = cursor.fetchone()
    if not has_created_by:
        cursor.execute("ALTER TABLE project_email_config ADD COLUMN created_by VARCHAR(50) NULL")
        print("  Added created_by column")
    
    cursor.execute("SHOW COLUMNS FROM project_email_config LIKE 'updated_by'")
    has_updated_by = cursor.fetchone()
    if not has_updated_by:
        cursor.execute("ALTER TABLE project_email_config ADD COLUMN updated_by VARCHAR(50) NULL")
        print("  Added updated_by column")
    
    # 修复 email_raw_message 表
    print("\nFixing email_raw_message...")
    
    cursor.execute("SHOW COLUMNS FROM email_raw_message LIKE 'created_by'")
    has_created_by = cursor.fetchone()
    if not has_created_by:
        cursor.execute("ALTER TABLE email_raw_message ADD COLUMN created_by VARCHAR(50) NULL")
        print("  Added created_by column")
    
    cursor.execute("SHOW COLUMNS FROM email_raw_message LIKE 'updated_by'")
    has_updated_by = cursor.fetchone()
    if not has_updated_by:
        cursor.execute("ALTER TABLE email_raw_message ADD COLUMN updated_by VARCHAR(50) NULL")
        print("  Added updated_by column")
    
    conn.commit()
    print("\nAll fixes completed successfully!")
    
except Exception as e:
    print(f"\nError: {e}")
    conn.rollback()
    
finally:
    cursor.close()
    conn.close()