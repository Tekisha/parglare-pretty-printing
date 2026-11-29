int counter;

int add(int a, int b) {
    return (a + b);
}

int factorial(int n) {
    int result = 1;
    int i;
    for (i = 2; i <= n; i++) {
        result = (result * i);
    }
    return result;
}

int max3(int a, int b, int c) {
    int m = a;
    if (b > m) {
        m = b;
    } else {
        m = m;
    }
    if (c > m) {
        m = c;
    }
    return m;
}

int gcd(int a, int b) {
    while (b != 0) {
        int t = b;
        b = (a % b);
        a = t;
    }
    return a;
}

int sum_to(int n) {
    int total = 0;
    while (n > 0) {
        total = (total + n);
        n--;
    }
    return total;
}

void log_value(int v) {
    printf("value: %d\n", v);
    return;
}

int main() {
    int x = (add(2, 3) * (4 - 1));
    int f = factorial(5);
    int m = max3(x, f, 7);
    int g = gcd(48, 18);
    counter = (counter + 1);
    log_value(m);
    log_value(g);
    return 0;
}