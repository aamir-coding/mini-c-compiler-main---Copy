int a;
int b = 10;
float pi = 3.14;
int scores[5];

a = b + 3;
scores[0] = 100;
scores[1] = 85;

if (a > 10) {
    int temp;
    temp = a * b;
    print(temp);
} else {
    print(a);
}

int i = 0;
while (i < 5) {
    scores[i] = i * 10;
    i = i + 1;
}

for (int j = 0; j < 3; j = j + 1) {
    print(scores[j]);
}

print("Compilation Complete");
