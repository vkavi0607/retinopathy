import h5py

def print_h5_structure(file_path):
    with h5py.File(file_path, 'r') as f:
        def print_attrs(name, obj):
            if isinstance(obj, h5py.Dataset):
                print(name, obj.shape)
        f.visititems(print_attrs)

print_h5_structure('models/best_aptos_model.h5')
