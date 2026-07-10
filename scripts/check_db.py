import pymysql

conn = pymysql.connect(host='localhost', user='root', password='wxf123', database='ppm_platform')
cursor = conn.cursor()

try:
    # Check current structure
    print("Current project_email_config structure:")
    cursor.execute("DESCRIBE project_email_config")
    for row in cursor.fetchall():
        print(f"  {row}")
    
    print("\nCurrent email_raw_message structure:")
    cursor.execute("DESCRIBE email_raw_message")
    for row in cursor.fetchall():
        print(f"  {row}")
    
except Exception as e:
    print(f"Error: {e}")
finally:
    cursor.close()
    conn.close()