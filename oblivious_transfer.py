#!/usr/bin/env python3
"""oblivious_transfer - 1-out-of-2 OT protocol simulation."""
import argparse, random, hashlib

def modinv(a, p):
    g, x, _ = _egcd(a % p, p)
    return x % p

def _egcd(a, b):
    if a == 0: return b, 0, 1
    g, x, y = _egcd(b % a, a)
    return g, y - (b // a) * x, x

def xor_encrypt(key, message):
    key_bytes = hashlib.sha256(str(key).encode()).digest()
    msg_bytes = message.encode() if isinstance(message, str) else message
    return bytes(m ^ k for m, k in zip(msg_bytes, key_bytes * (len(msg_bytes) // len(key_bytes) + 1)))

class OTSender:
    def __init__(self, m0, m1, p=104729, g=2):
        self.m0, self.m1, self.p, self.g = m0, m1, p, g
        self.a = random.randint(2, p-2)
        self.A = pow(g, self.a, p)
    def step1(self): return self.A
    def step3(self, B):
        k0 = pow(B, self.a, self.p)
        k1 = pow((B * modinv(self.A, self.p)) % self.p, self.a, self.p)
        e0 = xor_encrypt(k0, self.m0)
        e1 = xor_encrypt(k1, self.m1)
        return e0, e1

class OTReceiver:
    def __init__(self, choice, p=104729, g=2):
        self.choice, self.p, self.g = choice, p, g
        self.b = random.randint(2, p-2)
    def step2(self, A):
        self.A = A
        if self.choice == 0:
            self.B = pow(self.g, self.b, self.p)
        else:
            self.B = (A * pow(self.g, self.b, self.p)) % self.p
        return self.B
    def step4(self, e0, e1):
        k = pow(self.A, self.b, self.p)
        if self.choice == 0: return xor_encrypt(k, e0)
        else: return xor_encrypt(k, e1)

def main():
    ap = argparse.ArgumentParser(description="1-out-of-2 Oblivious Transfer")
    ap.add_argument("--choice", type=int, choices=[0, 1], default=1)
    args = ap.parse_args()
    m0, m1 = "secret0!", "secret1!"
    sender = OTSender(m0, m1)
    receiver = OTReceiver(args.choice)
    print("=== 1-out-of-2 Oblivious Transfer ===")
    print(f"Sender has: m0='{m0}', m1='{m1}'")
    print(f"Receiver wants: m{args.choice}")
    A = sender.step1()
    B = receiver.step2(A)
    e0, e1 = sender.step3(B)
    result = receiver.step4(e0, e1)
    decoded = result[:len(m0)].decode(errors='replace')
    expected = m0 if args.choice == 0 else m1
    print(f"\nReceiver got: '{decoded}'")
    print(f"Expected: '{expected}'")
    print(f"Sender knows choice? No (information-theoretic)")

if __name__ == "__main__":
    main()
