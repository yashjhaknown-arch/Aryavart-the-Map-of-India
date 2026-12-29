import sys;sys.path[:0]=['work/ocr','work/ocr/lib'];sys.path.append('work/ocr/lib2')
import torch,train
N=train.Net();N.load_state_dict(torch.load(sys.argv[1]));N.eval();torch.onnx.export(N,torch.ones(2,1,32,64),sys.argv[2],input_names=['x'],output_names=['y'],dynamic_axes={'x':{0:'b',3:'w'},'y':{0:'b',2:'t'}},opset_version=17,dynamo=False)
