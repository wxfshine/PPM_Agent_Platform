-- 更新用户密码为正确的 Argon2id 格式
USE ppm_platform;

UPDATE user SET password_hash = '$argon2id$v=19$m=65536,t=3,p=4$DoLbMqF7bj9Mu4DPsQcfew$qtGp1GYBC5pFXTkmpas6QuOtVkkKF9lwzu3Ekl/+kl4' WHERE email = 'wangxf@example.com';
UPDATE user SET password_hash = '$argon2id$v=19$m=65536,t=3,p=4$XXhvqoJOrrgmwvJZA5T2fg$vxl1ssiso/YUjPX1QKVG+sMYpJX+6zjwokeU2nYGVZY' WHERE email = 'wangxf_pm@example.com';
UPDATE user SET password_hash = '$argon2id$v=19$m=65536,t=3,p=4$8oVSxmRIp3mKFlH9K8f3Cg$vPTflHFtJsrh351BcGA+diCKYI/bx0z7fhbOPjTNEOg' WHERE email = 'wangxf_member@example.com';

SELECT email, password_hash FROM user;
