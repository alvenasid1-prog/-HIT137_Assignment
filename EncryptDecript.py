shift1=int(input("Enter shift1: "))
shift2=int(input("Enter shift2: "))

def encrypt():
    file=open("raw_text.txt","r")
    text=file.read()
    file.close()
    code=""
    for ch in text:
        if ch.islower():
            ordvalue=ord(ch)
            if ordvalue<=ord('m'):
                ciphervalue=ordvalue+(shift1*shift2)
                while ciphervalue>ord('z'):
                    x=ciphervalue-ord('z')
                    ciphervalue=ord('a')+x-1
            else:
                ciphervalue=ordvalue-(shift1+shift2)
                while ciphervalue<ord('a'):
                    x=ord('a')-ciphervalue
                    ciphervalue=ord('z')-x+1
            code+=chr(ciphervalue)
        elif ch.isupper():
            ordvalue=ord(ch)
            if ordvalue<=ord('M'):
                ciphervalue=ordvalue- shift1
                while ciphervalue<ord('A'):
                    x=ord('A')-ciphervalue
                    ciphervalue=ord('Z')-x+1
            else:
                ciphervalue=ordvalue+(shift2**2)
                while ciphervalue>ord('Z'):
                    x=ciphervalue-ord('Z')
                    ciphervalue=ord('A')+x-1
            code+=chr(ciphervalue)
        else:
            code+=ch
    file=open("encrypted_text.txt","w")
    file.write(code)
    file.close()

def decrypt():
    file=open("encrypted_text.txt","r")
    text=file.read()
    file.close()
    code=""
    for ch in text:
        if ch.islower():
            ordvalue=ord(ch)
            attempt=ordvalue-(shift1*shift2)
            while attempt<ord('a'):
                x=ord('a')-attempt
                attempt=ord('z')-x+1
            if ord('a')<=attempt<=ord('m'):
                code+=chr(attempt)
            else:
                attempt=ordvalue+(shift1+shift2)
                while attempt>ord('z'):
                    x=attempt-ord('z')
                    attempt=ord('a')+x-1
                code+=chr(attempt)
        elif ch.isupper():
            ordvalue=ord(ch)
            attempt=ordvalue+shift1
            while attempt>ord('Z'):
                x=attempt-ord('Z')
                attempt=ord('A')+x-1
            if ord('A')<=attempt<=ord('M'):
                code+=chr(attempt)
            else:
                attempt=ordvalue-(shift2**2)
                while attempt<ord('A'):
                    x=ord('A')-attempt
                    attempt=ord('Z')-x+1
                code+=chr(attempt)
        else:
            code+=ch
    file=open("decrypted_text.txt","w")
    file.write(code)
    file.close()

def verify():
    file=open("raw_text.txt","r")
    original=file.read()
    file.close()
    file=open("decrypted_text.txt","r")
    decrypted=file.read()
    file.close()
    if original==decrypted:
        print(" " * 70)
        print("=" * 70)
        print("Verification successful: Decrypted text matches the original.")
        print("=" * 70)
    else:
        print(" " * 70)
        print("=" * 70)
        print("Verification failed: Decrypted text does not match the original.")
        print("=" * 70)
encrypt()
decrypt()
verify()