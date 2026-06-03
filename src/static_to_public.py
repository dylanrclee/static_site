import os
import shutil

def static_to_public(static_path="./static", public_path="./public"):

    if os.path.exists(public_path):
        shutil.rmtree(public_path)
        os.mkdir(public_path)
    else:
        os.mkdir(public_path)

    path_list = os.listdir(static_path)
    for item in path_list:
        static_item_dir = f"{static_path}/{item}"
        public_item_dir = f"{public_path}/{item}"
        if os.path.isfile(static_item_dir):
            shutil.copy(static_item_dir, public_path)
            print(f'Copying {static_item_dir} to {public_path}')
        if os.path.isdir(static_item_dir):
            static_to_public(static_item_dir, public_item_dir)