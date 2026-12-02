# RTK Python APK Builder — Hindi Beginner Guide

Welcome! Is project ki madad se Python aur Kivy application ko Android APK mein build kar sakte hain.

Yeh guide Termux + Ubuntu ARM64 environment ke liye hai.

## 1. Project kya karta hai?

RTK Python APK Builder, Buildozer aur python-for-android ka use karke Python/Kivy application ka Android APK banata hai.

## 2. Zaroori environment

- Android phone with Termux
- Ubuntu ARM64 environment
- Python 3 with venv
- Java 21
- Android SDK and NDK 26.3.11579264
- QEMU x86_64
- GCC, G++, Clang 21 and LLVM tools
- Internet connection for initial dependency downloads

Note: Setup scripts sabhi system dependencies automatically install nahi karte. Pehle environment requirements check karein.

## 3. Project directory open karein

Ubuntu terminal mein:

    cd /root/RTK_PYTHON_APK_BUILDER

Apne actual project path ke hisaab se directory badlein.

## 4. Environment setup karein

    bash setup.sh

Yeh script project virtual environment check karegi, Python dependencies install karegi, SDK overlay ko preserve karegi aur Buildozer configuration generate karegi.

## 5. Environment check karein

    bash doctor.sh

Sabhi required checks PASS hone chahiye.

## 6. Project verify karein

    bash verify.sh

Yeh shell scripts, Python files, patches, tests aur available APK verify karega.

## 7. APK build karein

    bash build_apk.sh

Build complete hone tak terminal open rakhein.

Pehli build mein dependency downloads aur compilation ke kaaran samay lag sakta hai.

## 8. APK kahan milega?

    templates/hello_kivy/bin/

APK list karne ke liye:

    ls -lh templates/hello_kivy/bin/*.apk

## 9. Apna application banayein

Main Python application:

    templates/hello_kivy/main.py

Buildozer configuration template:

    templates/hello_kivy/buildozer.spec.in

Apna application edit karne ke baad dobara build karein:

    bash build_apk.sh

## 10. Common problems

Diagnostics:

    bash doctor.sh
    bash verify.sh

Disk space:

    df -h .

Build logs:

    ls -lt logs/

Build cache ko bina wajah delete na karein. SDK overlay ko bina backup overwrite na karein.

## 11. Security

- API keys aur passwords source code mein na rakhein.
- Private signing keys GitHub par upload na karein.
- Debug APK ko production release na samjhein.
- Unknown APKs install karne se pehle unki authenticity verify karein.

## 12. More help

English setup guide:

    docs/SETUP.md

Troubleshooting:

    docs/TROUBLESHOOTING.md

License:

    LICENSE

RTK Python APK Builder is distributed under Apache License 2.0.
