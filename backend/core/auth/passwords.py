import bcrypt


# Turn a plain password into a hash we can safely store
def hash_password(password):
    hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt())
    return hashed.decode()


# Check if a plain password matches a stored hash (True or False)
def check_password(password, password_hash):
    return bcrypt.checkpw(password.encode(), password_hash.encode())