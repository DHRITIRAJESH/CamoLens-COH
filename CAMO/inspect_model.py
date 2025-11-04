"""
Quick script to inspect your UNET model checkpoint
"""
import torch

print("🔍 Inspecting best_camouflage_unet.pth...")
print("=" * 60)

try:
    # Try loading the checkpoint
    checkpoint = torch.load('best_camouflage_unet.pth', map_location='cpu')
    
    print(f"✅ Model loaded successfully!")
    print(f"\nCheckpoint type: {type(checkpoint)}")
    
    if isinstance(checkpoint, dict):
        print(f"\nCheckpoint keys: {list(checkpoint.keys())}")
        
        if 'model_state_dict' in checkpoint:
            state_dict = checkpoint['model_state_dict']
            print(f"\nModel has {len(state_dict)} layers")
            print("\nFirst 10 layer names:")
            for i, key in enumerate(list(state_dict.keys())[:10]):
                shape = state_dict[key].shape if hasattr(state_dict[key], 'shape') else 'N/A'
                print(f"  {i+1}. {key}: {shape}")
        elif 'state_dict' in checkpoint:
            state_dict = checkpoint['state_dict']
            print(f"\nModel has {len(state_dict)} layers")
            print("\nFirst 10 layer names:")
            for i, key in enumerate(list(state_dict.keys())[:10]):
                shape = state_dict[key].shape if hasattr(state_dict[key], 'shape') else 'N/A'
                print(f"  {i+1}. {key}: {shape}")
        else:
            print(f"\nCheckpoint is a state dict with {len(checkpoint)} layers")
            print("\nFirst 10 layer names:")
            for i, key in enumerate(list(checkpoint.keys())[:10]):
                shape = checkpoint[key].shape if hasattr(checkpoint[key], 'shape') else 'N/A'
                print(f"  {i+1}. {key}: {shape}")
    else:
        print(f"\nCheckpoint is a model object: {type(checkpoint)}")
        if hasattr(checkpoint, 'state_dict'):
            state_dict = checkpoint.state_dict()
            print(f"Model has {len(state_dict)} layers")
    
    print("\n" + "=" * 60)
    print("✅ Inspection complete!")
    
except Exception as e:
    print(f"❌ Error loading model: {e}")
    import traceback
    traceback.print_exc()
