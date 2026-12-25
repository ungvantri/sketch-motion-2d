"""Đổi riêng nhánh phân vùng 24 bộ phận của BodyPix MobileNet 1.0 sang ONNX."""

import hashlib
import json
import urllib.request

import numpy as np

BASE = (
    "https://storage.googleapis.com/tfjs-models/savedmodel/bodypix/mobilenet/float/100/"
)
SOURCE_SHA256 = "d3eded4a93f2d381deffd9dff6e60c6d16dbb196f15623fabcfad959e820eafc"


def _download(filename):
    with urllib.request.urlopen(BASE + filename, timeout=90) as stream:
        return stream.read()


def download_parts():
    model = _download("model-stride16.json")
    weights = b"".join(_download(f"group1-shard{i}of4.bin") for i in range(1, 5))
    if hashlib.sha256(model + weights).hexdigest() != SOURCE_SHA256:
        raise ValueError("Sai phiên bản đồ thị hoặc trọng số BodyPix.")
    return _convert(model, weights)


def _convert(model, weights):
    """Chỉ áp dụng cho đồ thị đã kiểm tra ở trên, với đầu vào dạng 16n + 1."""
    from onnx import TensorProto, checker
    from onnx import helper as h
    from onnx import numpy_helper as nh

    graph = json.loads(model)
    tensors = {}
    offset = 0
    for param in graph["weightsManifest"][0]["weights"]:
        n = int(np.prod(param["shape"]))
        tensors[param["name"]] = np.frombuffer(weights, "<f4", n, offset).reshape(
            param["shape"]
        )
        offset += 4 * n
    if offset != len(weights):
        raise ValueError("Kích thước trọng số BodyPix không khớp.")
    nodes = []
    constants = []
    source = "image"
    for node in graph["modelTopology"]["node"]:
        op = node["op"]
        if op not in ("Conv2D", "DepthwiseConv2dNative"):
            continue
        key = node["input"][1]
        base = key.rsplit("/", 1)[0]
        if "/Conv2d_" not in key and "part_heatmap_2" not in key:
            continue
        weight = tensors[key]
        depthwise = op == "DepthwiseConv2dNative"
        bias = tensors[base + ("/depthwise_bias" if depthwise else "/Conv2D_bias")]
        # TensorFlow đặt kênh ở cuối. ONNX đặt kênh ở đầu và dùng
        # một nhóm cho mỗi kênh trong tích chập theo chiều sâu.
        weight = (
            weight.transpose(2, 3, 0, 1) if depthwise else weight.transpose(3, 2, 0, 1)
        )
        group = weight.shape[0] if depthwise else 1
        stride = int(node["attr"]["strides"]["list"]["i"][1])
        dilation = int(node["attr"]["dilations"]["list"]["i"][0])
        pad = (weight.shape[2] // 2) * dilation
        final = "part_heatmap_2" in key
        target = "scores" if final else base
        constants.extend(
            [nh.from_array(weight, base + ".w"), nh.from_array(bias, base + ".b")]
        )
        nodes.append(
            h.make_node(
                "Conv",
                [source, base + ".w", base + ".b"],
                [target],
                group=group,
                strides=[stride] * 2,
                dilations=[dilation] * 2,
                pads=[pad] * 4,
            )
        )
        if not final:
            nodes.append(
                h.make_node("Clip", [target], [target + ".relu"], min=0.0, max=6.0)
            )
            source = target + ".relu"
    g = h.make_graph(
        nodes,
        "BodyPix",
        [h.make_tensor_value_info("image", TensorProto.FLOAT, [1, 3, "h", "w"])],
        [h.make_tensor_value_info("scores", TensorProto.FLOAT, [1, 24, "oh", "ow"])],
        constants,
    )
    result = h.make_model(g, opset_imports=[h.make_opsetid("", 10)], ir_version=7)
    checker.check_model(result)
    return result.SerializeToString()
