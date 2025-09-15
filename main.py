import time
import math
import statistics
from pynput import keyboard

class KeystrokeDynamicsAuth:
    def __init__(self, password):
        self.password = password
        self.records = []
        self.average_timings = []
        self.threshold = None

    def get_timing(self, prompt):
        typed_chars = []
        intervals = []
        prev_time = None

        print(f"{prompt}: ", end="", flush=True)

        def on_press(key):
            nonlocal prev_time
            try:
                if key.char is not None and len(typed_chars) < len(self.password):
                    typed_chars.append(key.char)
                    curr_time = time.time()
                    if prev_time is not None:
                        intervals.append(curr_time - prev_time)
                    prev_time = curr_time
            except AttributeError:
                # Ignore special keys like shift, ctrl, etc.
                pass
            if len(typed_chars) >= len(self.password):
                return False  # stop listener

        with keyboard.Listener(on_press=on_press) as listener:
            listener.join()

        typed = ''.join(typed_chars)
        return typed, intervals

    def enroll(self):
        print(f"Please type your password 5 times for enrollment.")
        tries = 0
        while tries < 5:
            entered, times = self.get_timing(f"Attempt {tries + 1}")
            if entered != self.password:
                print("That didn't match the password. Try again.\n")
                continue
            self.records.append(times)
            tries += 1
            print(f"Attempt {tries} recorded.\n")

        length = len(self.password) - 1
        avg = []
        for i in range(length):
            ith_timings = [record[i] for record in self.records]
            avg.append(statistics.mean(ith_timings))

        self.average_timings = avg

        distances = []
        for record in self.records:
            d = math.sqrt(sum((record[i] - avg[i])**2 for i in range(length)))
            distances.append(d)
        self.threshold = 1.5 * statistics.mean(distances)

        print("Enrollment done! Average typing pattern saved.\n")

    def authenticate(self):
        entered, timings = self.get_timing("Enter your password to login")
        if entered != self.password:
            print("Password incorrect. Access denied!")
            return

        # Make sure timings list matches average length by padding zeros if needed
        while len(timings) < len(self.average_timings):
            timings.append(0)

        dist = math.sqrt(sum((timings[i] - self.average_timings[i])**2 for i in range(len(self.average_timings))))

        print(f"Threshold: {self.threshold:.4f}")
        print(f"Distance: {dist:.4f}")

        if dist < self.threshold:
            print("Access granted! Welcome back.")
        else:
            print("Access denied! Typing pattern did not match.")

def main():
    passwd = input("Set your password for enrollment: ")
    auth = KeystrokeDynamicsAuth(passwd)
    auth.enroll()
    auth.authenticate()

if __name__ == "__main__":
    main()
