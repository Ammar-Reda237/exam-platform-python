import hashlib


def hash_password(password):
    """تشفير الباسورد باستخدام SHA-256 عشان ميتخزنش نص صريح في قاعدة البيانات."""
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def verify_password(password, stored_hash):
    """مقارنة الباسورد المُدخل بالهاش المخزن."""
    return hash_password(password) == stored_hash
