# ✅ Import necessary modules
import face_recognition
import matplotlib.pyplot as plt
from google.colab import files
from PIL import Image
import numpy as np

# ✅ Upload reference image
print("Upload the reference image")
ref_upload = files.upload()
ref_image_path = list(ref_upload.keys())[0]
ref_image = face_recognition.load_image_file(ref_image_path)
ref_face_encodings = face_recognition.face_encodings(ref_image)

if not ref_face_encodings:
    raise ValueError("No face found in the reference image.")

ref_encoding = ref_face_encodings[0]
print("✅ Reference face encoding successful.")

# ✅ Upload test images
print("Upload test images")
test_uploads = files.upload()

# ✅ Compare and display results
for test_image_path in test_uploads.keys():
    test_image = face_recognition.load_image_file(test_image_path)
    test_face_encodings = face_recognition.face_encodings(test_image)

    if not test_face_encodings:
        print(f"❌ No face found in {test_image_path}")
        continue

    test_encoding = test_face_encodings[0]
    result = face_recognition.compare_faces([ref_encoding], test_encoding)[0]
    distance = face_recognition.face_distance([ref_encoding], test_encoding)[0]

    img = Image.open(test_image_path)
    plt.imshow(img)
    plt.axis('off')
    plt.title(f"{'✅ MATCH' if result else '❌ NO MATCH'}\nDistance: {distance:.4f}")
    plt.show()
