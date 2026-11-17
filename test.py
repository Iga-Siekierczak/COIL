print("================================")
print("       SNACK CHALLENGE!")
print("================================")

print("Welcome to the Snack Challenge!")
print("Guess the snack!")

score = 0

print("\nQuestion 1:")
print("I am yellow.")
print("I am salty.")
print("You can eat me at the cinema.")

answer = input("What am I? ").lower()

if answer == "popcorn":
    print("Correct! Well done!")
    score = score + 1
else:
    print("Wrong! The answer is popcorn.")

print("\nQuestion 2:")
print("I am sweet.")
print("I can be dark or white.")
print("Many people love me.")

answer = input("What am I? ").lower()

if answer == "chocolate":
    print("Correct! Great job!")
    score = score + 1
else:
    print("Wrong! The answer is chocolate.")

print("\nQuestion 3:")
print("I am round.")
print("I have cheese and tomato.")
print("You can eat me for lunch or dinner.")

answer = input("What am I? ").lower()

if answer == "pizza":
    print("Correct! Amazing!")
    score = score + 1
else:
    print("Wrong! The answer is pizza.")

print("\n================================")
print("          GAME OVER!")
print("================================")

print("Your score:", score, "/ 3")

if score == 3:
    print("Perfect! You are a snack expert!")
elif score == 2:
    print("Great job!")
else:
    print("Good try! Practice makes perfect!")
