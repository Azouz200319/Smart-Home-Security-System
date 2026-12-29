import cv2
import torch
import os
from facenet_pytorch import MTCNN, InceptionResnetV1

# Initialize models
device = 'cuda' if torch.cuda.is_available() else 'cpu'
mtcnn = MTCNN(keep_all=False, device=device)
resnet = InceptionResnetV1(pretrained='vggface2').eval().to(device)

# Function to add a new known face
def add_known_face(name, image_path):
    # Ensure the embeddings directory exists
    if not os.path.exists('embeddings'):
        os.makedirs('embeddings')

    # Create a folder for this person
    person_folder = os.path.join('embeddings', name)
    os.makedirs(person_folder, exist_ok=True)

    # Read and process the image
    image = cv2.imread(image_path)
    if image is None:
        print("[ERROR] Could not read the image file.")
        return

    # Detect face and extract embedding
    face = mtcnn(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
    if face is None:
        print("[ERROR] No face detected in the image.")
        return

    # Create and save the embedding
    embedding = resnet(face.unsqueeze(0).to(device)).detach().cpu()
    embedding_path = os.path.join(person_folder, f"embedding_{len(os.listdir(person_folder))}.pt")
    torch.save(embedding, embedding_path)

    print(f"[SUCCESS] {name} added with embedding saved to {embedding_path}.")

if __name__ == '__main__':
    name = input("Enter your name: ")
    image_path = input("Enter the path to your image: ")
    add_known_face(name, image_path)
