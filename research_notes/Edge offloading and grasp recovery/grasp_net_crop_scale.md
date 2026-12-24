# How GR-ConvNet and GG-CNN/GG-CNN2 depend on input crop, scale and camera geometry (as of December 2026)

Access labels on every citation: **[full text read]**, **[abstract only]**, **[search snippet only]**, **[code read]** (official or third-party repository file read in the browser, read-only; no code downloaded or run). "Foundational" = before 2021. Numbers are quoted only from text that was read. Published speed figures appear only where a paper reports them; none come from this project's runs.

Context check, for the report writer (arithmetic, not literature). The thesis says a 300 px frame covers ±142 mm at the floor from 0.40 m. That is 284 mm / 300 px ≈ 0.95 mm per pixel, or 1.06 px/mm, and a half-angle of atan(142/400) ≈ 19.5°, so a field of view of about 39°. The central 224 px crop covers ±106 mm, which is 212 × 212 mm, about 50% of the 300 × 300 mm bin floor. Under a pinhole model, image size scales as 1/distance. Going from 0.40 m to 0.495 m therefore shrinks objects at the floor to 0.40/0.495 = 0.81 of their size, about 19% smaller, not 16%. The full frame would then reach about ±176 mm and the centre crop about ±131 mm. A 16% reduction would fit if both heights were measured from a plane about 0.1 m above the imaged surface (for example (0.40 + 0.1)/(0.495 + 0.1) ≈ 0.84). The caller should check which reference plane the thesis uses.

## Q1. What the GR-ConvNet and GG-CNN papers and reference code do for preprocessing, and which camera setups they used

### Takeaway
Both papers describe preprocessing only loosely ("cropped, resized, normalized", "cropped to a square, and scaled to 300 × 300"), and neither gives the pixels-per-mm scale of its training data. The code is more specific:
- **Training crops are object-centred.** The Cornell crop is centred on the ground-truth grasps; Jacquard images are resized from 1024 px, not cropped.
- **Zoom augmentation only enlarges objects.** Both repos zoom by 1× to 2×, and never shrink objects.
- **Depth is normalised by subtracting the mean.**
- **The live inference crops differ.** GR-ConvNet's code takes a fixed central 224 px crop of a 640 × 480 frame with no resize. GG-CNN's robot code takes a central 400 px crop resized to 300 (0.75×).
- **Only GG-CNN gives a camera height:** about 350–400 mm above the table, with a wrist-mounted SR300. GR-ConvNet's D435 was "mounted behind the robot arm looking over the shoulder", with no height given.

### Cited Findings

**GR-ConvNet paper (Kumra, Joshi, Sahin, IROS 2020; foundational)**
- At inference, the input "is pre-processed where it is cropped, resized, and normalized. If the input has a depth image, it is inpainted"; the network takes a "224 × 224 n-channel processed input image" — [Kumra et al., IROS 2020, arXiv:1909.04810v4](https://arxiv.org/abs/1909.04810) [full text read]
- Cornell is 1035 RGB-D images at 640 × 480 of 240 objects, with 5110 positive and 2909 negative grasps. It is augmented "using random crops, zooms, and rotations which effectively has 51k grasp examples", and only positive grasps are used. Jacquard (54k images, 1.1M grasps) is used with "no augmentation" — [Kumra et al. 2020](https://arxiv.org/abs/1909.04810) [full text read]
- Camera: "Intel RealSense Depth Camera D435" on a 7-DoF Baxter. "The camera was mounted behind the robot arm looking over the shoulder." No camera height, field of view or object pixel scale is given — [Kumra et al. 2020](https://arxiv.org/abs/1909.04810) [full text read]
- Dataset results:
  - Cornell 97.7% image-wise and 96.6% object-wise (RGB-D), at 20 ms per image
  - Jacquard 93.7% (depth), 91.8% (RGB), 94.6% (RGB-D); Table IV lists GG-CNN2 at 84
  
  — [Kumra et al. 2020](https://arxiv.org/abs/1909.04810) [full text read]
- Robot results: household 334/350 (95.4%; 35 objects × 10 poses), adversarial 93/100, clutter 93.5% (10 runs, 60 objects). Failures were attributed to "inaccurate depth information coming from the camera and the gripper misalignment"; a transparent bottle failed — [Kumra et al. 2020](https://arxiv.org/abs/1909.04810) [full text read]

**GR-ConvNet reference code (skumra/robotic-grasping, read-only)**
- **Live input (`CameraData`).** Defaults are `width=640`, `height=480`, `output_size=224`. The crop is a fixed centred square: left = (640 − 224)//2 = 208, top = (480 − 224)//2 = 128. The resize step is commented out, and the class does not inpaint — [camera_data.py](https://raw.githubusercontent.com/skumra/robotic-grasping/master/utils/data/camera_data.py) [code read]
- **Live inference (`grasp_generator.py`).** It builds `CameraData(include_depth=True, include_rgb=True)`, so the defaults above apply. Depth is `depth * cam_depth_scale - 0.04`, and grasp centres are shifted back by the crop's `top_left`. No inpainting appears in this file — [grasp_generator.py](https://raw.githubusercontent.com/skumra/robotic-grasping/master/inference/grasp_generator.py) [code read]
- **Normalisation and inpainting (`image.py`).**
  - Depth normalisation is `np.clip((img - img.mean()), -1, 1)`, with no division.
  - RGB is divided by 255, then one global mean is subtracted.
  - `inpaint()` scales depth by its maximum absolute value and runs `cv2.inpaint(..., 1, cv2.INPAINT_NS)` (radius 1, Navier–Stokes).
  - `zoom(factor)` crops the central `factor` fraction and resizes it back, so factor 0.5 magnifies 2×.
  
  — [image.py](https://raw.githubusercontent.com/skumra/robotic-grasping/master/utils/dataset_processing/image.py) [code read]
- **Cornell crop.** The crop is centred on the ground-truth grasp centre (`center = gtbbs.center`) and clamped inside 640 × 480 — [cornell_data.py](https://raw.githubusercontent.com/skumra/robotic-grasping/master/utils/data/cornell_data.py) [code read]
- **Jacquard path.** There is no crop: images are resized to `output_size`, with grasps scaled by `output_size / 1024.0` — [jacquard_data.py](https://raw.githubusercontent.com/skumra/robotic-grasping/master/utils/data/jacquard_data.py) [code read]
- **Augmentation (`grasp_data.py`).**
  - Random rotation is one of {0, 90°, 180°, 270°}.
  - Random zoom is `np.random.uniform(0.5, 1.0)`.
  - The default `output_size` is 224.
  - The width map is clipped to `output_size/2` (112 px at 224) and normalised.
  
  — [grasp_data.py](https://raw.githubusercontent.com/skumra/robotic-grasping/master/utils/data/grasp_data.py) [code read]
- **Training defaults (`train_network.py`).** `--input-size` defaults to 224, and RGB-D is on by default (`--use-depth 1`, `--use-rgb 1`). `random_rotate=True` and `random_zoom=True` are hard-coded, with no command-line switch — [train_network.py](https://raw.githubusercontent.com/skumra/robotic-grasping/master/train_network.py) [code read]
- **README.** The example Jacquard training and evaluation commands use `--input-size 300`, and the README does not describe camera height or preprocessing — [robotic-grasping README](https://github.com/skumra/robotic-grasping) [code read]

**GG-CNN paper (Morrison, Corke, Leitner, RSS 2018; foundational)**
- **Depth input.** "As the Cornell Grasping Dataset is captured with a real camera it already contains realistic sensor noise and therefore no noise addition is required. The depth images are inpainted using OpenCV … We subtract the mean of each depth image, centring its value around 0 to provide depth invariance" — [Morrison et al., RSS 2018, arXiv:1804.05172v2](https://arxiv.org/abs/1804.05172) [full text read]
- **Training data and outputs.** Cornell is augmented "with random crops, zooms and rotations to create a set of 8840 depth images … effectively incorporating 51,100 grasp examples". Inputs and outputs are 300 × 300; width is in pixels (maximum 150) and scaled by 1/150; the network has 62,420 parameters — [Morrison et al. 2018](https://arxiv.org/abs/1804.05172) [full text read]
- **Inference pipeline.** "The depth image is first cropped to a square, and scaled to 300 × 300 pixels"; invalid depth is then inpainted with OpenCV, and the quality map is smoothed with a Gaussian kernel — [Morrison et al. 2018](https://arxiv.org/abs/1804.05172) [full text read]
- **Camera and geometry.**
  - Intel RealSense SR300, wrist-mounted, "approximately 80 mm above the closed fingertips and inclined at 14°"
  - Open-loop: the camera is "approximately 350 mm above and parallel to the surface of the table"
  - Closed-loop: it starts "approximately 400 mm above"
  - The workspace is "approximately 250×300 mm"
  
  — [Morrison et al. 2018](https://arxiv.org/abs/1804.05172) [full text read]
- **Sensor and gripper limits.** The SR300 is specified to 200 mm but is inaccurate below 150 mm, so updates stop about 70 mm from the object. It gives no valid depth "on many black or reflective objects". Gripper width is limited to about 70 mm, and objects under 15 mm tall cannot be grasped — [Morrison et al. 2018](https://arxiv.org/abs/1804.05172) [full text read]
- **Static results.** Adversarial objects: 84% (67/80) open-loop and 81% (65/80) closed-loop. Household objects: 92% (110/120) and 91% (109/120). Published timing: 6 ms for the network and 19 ms for the full pipeline (GTX 1070) — [Morrison et al. 2018](https://arxiv.org/abs/1804.05172) [full text read]
- **Journal version.** *Learning robust, real-time, reactive robotic grasping*, IJRR 39 (2020; the search record says pp. 183–201) introduces GG-CNN2. The SAGE landing page returned HTTP 403, so its content was not read. The search snippet reports 84% on adversarial objects, 94% on household items and 88% on household objects moved during the grasp — [IJRR DOI 10.1177/0278364919859066](https://journals.sagepub.com/doi/10.1177/0278364919859066) [search snippet only]

**GG-CNN reference code (dougsm/ggcnn and dougsm/ggcnn_kinova_grasping, read-only)**
- **Dataset class (`grasp_data.py`).** `output_size=300` and depth-only by default (`include_rgb=False`). When on, random zoom is `uniform(0.5, 1.0)` and random rotation is a multiple of 90°. Width is clipped to 0–150 px and divided by 150 — [ggcnn grasp_data.py](https://raw.githubusercontent.com/dougsm/ggcnn/master/utils/data/grasp_data.py) [code read]
- **Training script (`train_ggcnn.py`).** `random_rotate=True` and `random_zoom=True` are hard-coded for both the training and the validation datasets. Input is 300 × 300, and `--use-rgb` defaults to 0 — [train_ggcnn.py](https://raw.githubusercontent.com/dougsm/ggcnn/master/train_ggcnn.py) [code read]
- **Dataset crops.** The Cornell crop is centred on the ground-truth grasp centre and clamped to 640 × 480. Jacquard is resized from 1024 with no crop — [ggcnn cornell_data.py](https://raw.githubusercontent.com/dougsm/ggcnn/master/utils/data/cornell_data.py), [ggcnn jacquard_data.py](https://raw.githubusercontent.com/dougsm/ggcnn/master/utils/data/jacquard_data.py) [code read]
- **Robot inference (`run_ggcnn.py`).**
  - Crop: `crop_size = 400`, centred (rows 40–440, columns 120–520 of 640 × 480), then `cv2.resize` to 300 × 300, a 0.75× downscale.
  - Depth clean-up: NaN pixels set to 0, inpainted with `cv2.INPAINT_NS` (radius 1), then mean-subtracted and clipped to ±1.
  - Output filtering: Gaussian σ = 5.0 on quality and 2.0 on angle; width × 150.
  - Intrinsics from `camera_info` are used only to back-project the chosen pixel.
  
  — [run_ggcnn.py](https://raw.githubusercontent.com/dougsm/ggcnn_kinova_grasping/master/ggcnn_kinova_grasping/scripts/run_ggcnn.py) [code read]
- **Kinova README.** The implementation is "specific to a Kinova Mico robot and Intel Realsense SR300 camera", and the camera is wrist-mounted — [ggcnn_kinova_grasping README](https://github.com/dougsm/ggcnn_kinova_grasping) [code read]

**Training datasets: what is known about their geometry**
- **Jacquard (Depierre et al., IROS 2018; foundational).**
  - Objects: ShapeNetSem models rescaled so that "the longest side of its bounding box has a length between 8 and 90 cm".
  - Gripper: maximum opening 10 cm, jaw sizes {1, 2, 3, 4, 6} cm.
  - Depth: rather than adding Gaussian noise, they "rendered two more RGB synthetic images" to produce a stereo depth image alongside the true depth.
  - Camera distance and field of view are not stated in the text read.
  
  — [Depierre et al., Jacquard, arXiv:1803.11469](https://arxiv.org/abs/1803.11469) [full text read]
- **Cornell (Lenz, Lee, Saxena, IJRR 2015; foundational).** 1035 images; Kinect RGB-D at 640 × 480 in the robot experiments. The text read gives no camera-to-table distance for the dataset images, and notes the dataset "background … is white" — [Lenz et al., IJRR 2015, author PDF](https://web.eecs.umich.edu/~honglak/deep_learning_grasping_ijrr2015.pdf) [full text read]

**GR-ConvNet v2 (Kumra, Joshi, Sahin, Sensors 2022)**
- Input is again "cropped, resized, and normalized", 224 × 224, with depth inpainted.
- GraspNet-1Billion images (1280 × 720) are cropped to 720 × 720 "around the mean center of the ground-truth bounding box", which is again object-centred.
- The real robot is a Baxter with a statically mounted D435 at 640 × 480. Camera height is not stated.

— [Kumra et al., GR-ConvNet v2, Sensors 2022 (PMC9415764)](https://pmc.ncbi.nlm.nih.gov/articles/PMC9415764/) [full text read, first 100k of 127k characters]

### Inferences
- **Training sees objects at their native size or larger, never smaller.** Both repos use `zoom = U(0.5, 1.0)`, and `zoom(f)` keeps the central fraction f and resizes it back. So training sees objects at 1× to 2× their native dataset pixel size:
  - Cornell: native Kinect scale, 224 or 300 crop with no resize.
  - Jacquard: 1024 → 224, a factor of 0.219, so 0.22× to 0.44× of the render scale.
  
  The networks have never been trained on objects smaller than the native scale. A camera raised from 0.40 m to 0.495 m makes objects smaller. Whether that moves the thesis inputs away from or towards the training range depends on Cornell's or Jacquard's native mm/px, which neither paper reports (see Gaps).
- **Object-centred crops match training; fixed centre crops do not.** GR-ConvNet and GG-CNN were both trained on crops centred on the object's grasps (Cornell), on whole object-centred renders (Jacquard), or on crops around the mean ground-truth centre (GraspNet-1Billion in v2). An object-centred crop at inference therefore reproduces the training placement more closely than a fixed centre crop. The GR-ConvNet repo's live path uses a fixed centre crop, which assumes the object sits near the image centre. GG-CNN's robot experiments made that assumption true by placing the camera above the object.
- **GG-CNN's own robot code changed the scale.** Its 400 → 300 resize (0.75×) differs from its 300 px native-scale Cornell training crops. So "resize versus crop" changed pixel scale even in the authors' own system. The thesis's GG-CNN2 full-frame input (300 px, no resize) is not what either reference pipeline does.
- **Mean subtraction removes absolute depth but nothing else.** It makes the input invariant to a uniform depth offset, which is the paper's "depth invariance". It does not make the input invariant to pixel scale. The mean also depends on what the crop contains (bin floor, walls, the object), so an object-centred and a centre crop of the same scene give different normalised inputs.
- **Width outputs are in pixels, so scale moves them.** GR-ConvNet's width labels are clipped at 112 px for a 224 input, which is about 106 mm at 0.95 mm/px (0.40 m) and about 131 mm at about 1.17 mm/px (0.495 m). GG-CNN's 150 px cap is about 142 mm at 0.40 m. For EGAD objects scaled to fit a gripper, these caps are unlikely to bind.
- **The live code path does not match the paper on inpainting.** In the files read, GR-ConvNet's live path has no inpainting step, although the paper says depth is inpainted. Simulated depth without holes makes this moot unless noise or dropout is added.

### Gaps
- Neither paper reports the camera distance or mm/px of Cornell or Jacquard images, and no source read gives them. The Jacquard paper's rendering section, as read, gives object sizes but no camera distance or field of view.
- The GG-CNN2 IJRR text, including any GG-CNN2 preprocessing and Jacquard details, was not readable (SAGE 403).
- It was not checked whether GR-ConvNet's `RealSenseCamera` class or the Cornell depth-generation script inpaints; those files were not read.
- There is a discrepancy: the GR-ConvNet paper says Jacquard was trained without augmentation, but `train_network.py` hard-codes random rotation and zoom for every dataset. Which setting the released Jacquard weights used is unknown. So is whether they were trained at 224 or 300; the README example uses 300.

## Q2. Published evidence on sensitivity to object scale, camera height, crop position or resolution, and remedies

### Takeaway
No peer-reviewed study was found that varies camera height, pixel scale or crop placement for GG-CNN or GR-ConvNet and reports the effect on grasp success. The evidence is indirect:
- object size relative to the gripper changes graspability non-linearly (EGAD)
- small grasps are systematically under-detected (scale-balanced learning on GraspNet-1Billion)
- top-down image methods depend on viewpoint (MVGrasp; Multi-View Picking; VGQ-CNN)
- one evaluation that transferred a Jacquard model to a real robot deliberately placed the camera to mimic the Jacquard viewpoint

The remedies in the literature are zoom augmentation (built into both codebases), multi-view or virtual top-down rendering, scale-balanced losses and object-balanced sampling.

### Cited Findings
- **Object size and gripper (EGAD).** "Size effects the overall graspability in a nonlinear way depending on the object's geometry" (75th-percentile grasp quality against object size as a fraction of gripper width, Fig. 5). EGAD therefore fixes one scaling for all experiments: "each object is scaled such that its minimum bounding box dimension is no more than 80% of the gripper width" — [Morrison, Corke, Leitner, EGAD!, IEEE RA-L 2020, arXiv:2003.01314v3](https://arxiv.org/abs/2003.01314) [full text read; foundational]
- **Small grasps (Ma & Huang, CoRL 2022).**
  - Grasp scale is defined as "the minimal width between two fingers of the gripper"; small is 0–4 cm, medium 4–7 cm and large 7–10 cm (10 cm maximum width).
  - On RealSense D435 scenes, the baseline's small-scale AP is 9.44 (seen), 5.15 (similar) and 4.91 (novel). The large-scale AP is 54.13, 47.82 and 19.83.
  - Their multi-scale grouping plus scale-balanced loss plus object-balanced sampling raises small-scale AP to 18.29, 10.03 and 9.29.
  - Sensor noise "is serious, which degrades shape description, in particular for small regions".
  
  This is a 6-DoF point-cloud method, not GG-CNN or GR-ConvNet — [Ma & Huang, *Towards Scale Balanced 6-DoF Grasp Detection in Cluttered Scenes*, CoRL 2022, PMLR 205](https://proceedings.mlr.press/v205/ma23a/ma23a.pdf) [full text read]
- **Viewpoint (MVGrasp).** The view-based approaches reviewed are "highly dependent on the camera viewpoint (top-down view)". For GG-CNN, DexNet and GR-ConvNet, "the majority of failures are caused by predicting the center of grasp point at the edge of an object", and "even very small transformation errors can amplify such problems" — [Kasaei & Kasaei, MVGrasp (arXiv:2103.10997; journal version reported as *Robotics and Autonomous Systems* 2022, doi:10.1016/j.robot.2022.104313)](https://ar5iv.labs.arxiv.org/html/2103.10997) [full text read (arXiv version); journal venue known from search snippet only]
- **Viewpoint (Multi-View Picking).** Choosing viewpoints actively during reaching gave 80% grasp success in clutter (20 objects), "12 percentage points" better than a single-viewpoint grasp detector — [Morrison, Corke, Leitner, Multi-View Picking, ICRA 2019, arXiv:1809.08564](https://arxiv.org/abs/1809.08564) [abstract only; foundational]
- **Camera pose (VGQ-CNN).** VGQ-CNN, trained on grasps seen from many camera poses, reaches 82.1% balanced accuracy across varied poses. For overhead cameras and top grasps it reaches 74.2%, against 76.6% for GQ-CNN. This is evidence that fixed-camera image networks are trained for one viewpoint — [Konrad, McDonald, Villing, VGQ-CNN, IJCNN 2022, arXiv:2203.04874](https://arxiv.org/abs/2203.04874) [abstract only]
- **Matching the training viewpoint (Prew et al.).** A Jacquard-trained model was transferred to a real WidowX arm: "The camera is placed above the scene to mimic that of the JGD but otherwise no transfer learning took place"; the SR300 was "in the same orientation of that used in the JGD". It reached 77% mean success on the 49 EGAD objects over 980 trials — [Prew, Breckon, Bordewich, Beierholm, *Evaluating Gaussian Grasp Maps for Generative Grasping Models*, IJCNN 2022, arXiv:2206.00432](https://arxiv.org/abs/2206.00432) [full text read (arXiv version); venue IJCNN 2022 known from search snippet only]
- **Remedies in the reference code.** Both reference trainers apply random zoom U(0.5, 1.0) and random 90° rotations, hard-coded on — [GR-ConvNet train_network.py](https://raw.githubusercontent.com/skumra/robotic-grasping/master/train_network.py), [GG-CNN train_ggcnn.py](https://raw.githubusercontent.com/dougsm/ggcnn/master/train_ggcnn.py) [code read]
- **Resolution in the original pipelines.** GG-CNN's robot pipeline downsamples a 400 px crop to 300 px, and GR-ConvNet's uses a 224 px crop at native resolution — [run_ggcnn.py](https://raw.githubusercontent.com/dougsm/ggcnn_kinova_grasping/master/ggcnn_kinova_grasping/scripts/run_ggcnn.py), [camera_data.py](https://raw.githubusercontent.com/skumra/robotic-grasping/master/utils/data/camera_data.py) [code read]
- **Pre-2015 work (foundational).** Saxena et al. predict grasp points from image patches, trained on synthetic images (NIPS 2006). The page read has no statement on scale or camera distance. A search snippet says they used features "at multiple spatial scales (3 in the experiments)", but that was not verified on the page opened — [Saxena, Driemeyer, Kearns, Ng, *Robotic Grasping of Novel Objects*, NIPS 2006](https://papers.nips.cc/paper/3010-robotic-grasping-of-novel-objects) [abstract only; multi-scale detail search snippet only]

### Inferences
- **No dose–response curve exists.** There is no published curve of GG-CNN or GR-ConvNet grasp success against camera height or mm/px. The thesis's planned 0.40 → 0.495 m change therefore has no direct published reference; the closest guidance is to match the training viewpoint (Prew et al.).
- **Zoom augmentation covers only one direction.** It protects against objects appearing larger than in training, up to 2×, but not smaller (see Q1). Raising the camera makes objects smaller, so it is the direction the stock augmentation does not cover, unless the thesis's native mm/px is already larger than the training scale.
- **Small objects may suffer more from a higher camera.** Ma & Huang's small-scale results come from a different architecture, but suggest that shrinking objects in pixels hurts small grasps (under 4 cm) most. Many EGAD objects are small after scaling to the gripper.

### Gaps
- **No controlled sweep was found.** No peer-reviewed paper was found that varies camera height, input resolution (224 against 300 against others) or crop placement for GG-CNN, GG-CNN2 or GR-ConvNet and measures grasp success.
  - Searches: S5, S6, S9, S13.
  - Pre-2015 checks: S16 (Saxena line of work) and S18 (Jiang, Moseson, Saxena, ICRA 2011, the rectangle representation). Neither found older work measuring camera-distance sensitivity of learned grasp detectors.
  - IEEE Xplore and Google Scholar were not searched directly. This is a statement about what was found, not a claim that none exists.
- **High-resolution and input-size claims were not opened.** The search returned high-resolution grasp networks (arXiv:2209.07459) and input-size remarks (arXiv:1803.01356, which used 400 × 400 Cornell crops). Neither was opened, and both appear to be preprints in the results seen, so they are not cited as findings.
- **GQ-CNN camera-pose limits were not verified.** A search snippet (FogROS, arXiv:2108.11355) says Dex-Net's pre-trained GQ-CNN models may need retraining when camera pose or intrinsics change. It was not opened, so it is not cited.

## Q3. Transfer to simulation, new object sets (EGAD, YCB) and bin picking, and preprocessing differences that explain failures

### Takeaway
- **Simulation (YCB).** Both networks transfer to simulated YCB scenes with 72–98% isolated-object success, depending on who ran the test and how. GR-ConvNet beats GG-CNN in every published comparison found.
- **EGAD.** Cornell-trained GG-CNN reached 58% on the real EGAD set (69% on the easiest row, 40% on the hardest). A Jacquard-trained UNet, with the camera placed to mimic Jacquard, reached 77%.
- **Cross-dataset.** Cornell-trained models transfer poorly to Jacquard's wider object range (54% against 87% within Cornell, for AlexNet), while Jacquard-trained models transfer well to Cornell (82%).
- **Bin picking.** No peer-reviewed evaluation of GG-CNN or GR-ConvNet in a walled bin was found.
- **Stated failure causes.** These are grasp depth relative to the grasp centre, grasp centres at object edges, orientation bias, inaccurate depth (transparent, black or reflective objects) and viewpoint. None of the papers names crop placement or pixel scale as a failure cause, and none tested them.

### Cited Findings
- **GR-ConvNet v2 in PyBullet** (UR5e, Robotiq 2F-140, YCB objects, 200 attempts per cell; Table 7, pick success %):

  | Network | Trained on | Isolated | Cluttered (10 objects dropped into a box) |
  |---|---|---|---|
  | GG-CNN | Cornell | 79.0 | 74.5 |
  | GG-CNN | Jacquard | 85.5 | 82.0 |
  | GR-ConvNet v2 | Cornell | 98.0 | 92.0 |
  | GR-ConvNet v2 | Jacquard | 97.5 | 96.5 |

  Camera height, field of view and sim-specific crop are not stated. The text's claimed gains (12.5% and 14.5%) do not match any single pairing in Table 7 — [Kumra et al., Sensors 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC9415764/) [full text read, partial]
- **GraspNet-1Billion with the rectangle metric** (cropped 720 × 720; Table 6). GR-ConvNet v2 scores 97.9 seen, 96.0 similar and 90.5 novel; GR-ConvNet scores 96.2, 94.8 and 87.9. The abstract's 97.4% matches no Table 6 entry — [Kumra et al., Sensors 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC9415764/) [full text read, partial]
- **MVGrasp comparison** (Gazebo, mirroring a real UR5e with Robotiq 2F-140 and a tripod Kinect). Baselines "have access to global projected top-down view of the full scene"; no crop size is given.

  | Scenario | GPD | GG-CNN | DexNet | GR-ConvNet | MVGrasp |
  |---|---|---|---|---|---|
  | Isolated, sim (n = 1000) | 78.7 | 72.6 | 79.4 | 81.4 | 92.6 |
  | Isolated, real (n = 100) | 81 | 78 | 81 | 84 | 93 |
  | Packed, sim | 0.54 | 0.55 | 0.71 | 0.76 | 0.84 |
  | Packed, real | 0.65 | 0.46 | 0.70 | 0.74 | 0.90 |
  | Pile, sim | 0.62 | 0.64 | 0.72 | 0.72 | 0.75 |
  | Pile, real | 0.55 | 0.57 | 0.64 | 0.69 | 0.82 |

  Isolated rows are percentages; packed and pile rows are fractions, as in the paper. For GR-ConvNet the paper adds that "changing illumination and brightness affect its performance" — [Kasaei & Kasaei, MVGrasp](https://ar5iv.labs.arxiv.org/html/2103.10997) [full text read, arXiv version]
- **A third-party PyBullet setup** (the cognitive_robotics_manipulation repository, whose README cites GR-ConvNet and MVGrasp; not a peer-reviewed paper).
  - Camera: `Camera((0.05, -0.52, 1.9), (0.05, -0.52, 0.785), 0.2, 2.0, (224, 224), 40)`, with the table top at `Z_TABLE_TOP = 0.785`. The camera is 1.115 m above the table, with a 40° field of view, rendering directly at 224 × 224. `simulation.py` does no crop or resize.
  - Weights: Cornell-trained GR-ConvNet, `cornell-randsplit-rgbd-grconvnet3-drop1-ch32/epoch_19_iou_0.98`.
  
  — [simulation.py](https://raw.githubusercontent.com/SeyedHamidreza/cognitive_robotics_manipulation/master/simulation.py), [env.py](https://raw.githubusercontent.com/SeyedHamidreza/cognitive_robotics_manipulation/master/environment/env.py), [README](https://github.com/SeyedHamidreza/cognitive_robotics_manipulation) [code read]
- **GG-CNN on real EGAD** (Cornell-trained GG-CNN; Franka Panda; 75 mm fingers; D435 on the end effector; "fixed viewpoint"; 49 objects × 20 = 980 attempts).
  - Success fell from 69% (row A) to 40% (row G), with 58% overall.
  - Failure modes:
    - grasp depth "computed relative to the grasp's centre, resulting in grasps that are too shallow" (E0, C1, D1, and round objects A0–B2)
    - grasps "oriented perpendicular to an object's major axis"
    - top-down-only grasps
  - Camera height and crop are not stated.
  
  — [Morrison et al., EGAD!, RA-L 2020](https://arxiv.org/abs/2003.01314) [full text read; foundational]
- **Jacquard-trained models in simulation and on EGAD (Prew et al.).**
  - Training used only "the true simulated depth image", not stereo depth.
  - On the Jacquard simulated-grasp-trial (SGT) server, rectangle-metric accuracy at IoU 25% overstates success. GG-CNN2 scores 93.98% IoU against 85.41% SGT, and GR-ConvNet 93.69% against 85.36%. The best UNet with strong Gaussian maps reaches 87.94% SGT on 5449 scenes, against 85.69% with binary maps.
  - On real EGAD with the camera mimicking Jacquard, success was 77% overall (row A 0.88, row G 0.59). The authors call this "not directly comparable" with EGAD's 58%.
  - Published timings: GG-CNN2 (72k parameters) 12–14 ms, GR-ConvNet (1.9M) 38–40 ms, on a GTX 1080 Ti.
  
  — [Prew et al., IJCNN 2022](https://arxiv.org/abs/2206.00432) [full text read, arXiv version]
- **Cross-dataset transfer (AlexNet, not GG-CNN or GR-ConvNet).**

  | Trained on | Tested on Cornell (rectangle) | Tested on Jacquard (rectangle) | Jacquard simulated grasp trials |
  |---|---|---|---|
  | Cornell | 86.88% ± 2.57 | 54.28% ± 1.22 | 42.76% ± 0.91 |
  | Jacquard | 81.92% ± 1.95 | 74.21% ± 0.71 | 72.42% ± 0.80 |

  On a real Fanuc arm, Jacquard-trained AlexNet reached 78.43% success, "6 points higher" than the Cornell-trained one — [Depierre et al., IROS 2018](https://arxiv.org/abs/1803.11469) [full text read; foundational]
- **GR-ConvNet failure causes (original paper).** The most common failures were low grasp scores and slips, attributed to inaccurate depth and gripper misalignment from collisions; the transparent bottle failed because of reflections — [Kumra et al. 2020](https://arxiv.org/abs/1909.04810) [full text read]
- **GG-CNN and GG-CNN2 on tools** (Kinect v2 on a tripod; camera height not stated). Seen and unseen tools, 10 grasps each:
  - GG-CNN with fixed depth: 62% and 73.64%
  - GG-CNN2 with fixed depth: 94.8% and 78.18%
  - GG-CNN2 with segmentation: 85.6% and 90%
  
  Low weight: the preprocessing is under-described — [Kim, Nocentini, Bashir, Cavallo, *Robotics* 12(2):41, 2023](https://www.mdpi.com/2218-6581/12/2/41) [full text read]

### Inferences
- **Simulated success depends on who set up the simulator.** GR-ConvNet's simulated isolated-object success ranges from 81.4% (MVGrasp's Gazebo, global top-down view) to 98.0% (its authors' PyBullet). The camera geometry is unreported in both. A plausible reading is that set-up differences, including camera and crop, are at least as large as the architecture differences. The papers do not isolate this.
- **Third-party simulators use a very different pixel scale from the thesis.** In the third-party PyBullet repo, the camera is 1.115 m above the table with a 40° field of view, rendering at 224 px. That gives about 2 × 1.115 × tan 20° ≈ 0.81 m across 224 px, about 3.6 mm/px at the table. This assumes PyBullet's fov argument is the vertical angle, which is not verified here. The thesis's rig is about 0.95 mm/px, roughly 3.8× finer, yet the same Cornell-trained weights are used in both. The published success numbers therefore do not tell the thesis which height is "right".
- **The thesis's EGAD results may be lower partly for reasons unrelated to camera or crop.** EGAD's own GG-CNN result (58%) and its failure analysis (shallow grasp depth, orientation bias) come from depth-relative grasp heights, not crop. Because EGAD is scaled to the gripper, many objects are small in pixels.
- **Bin walls matter for crop placement.** In bins, a fixed centre crop excludes the area near the walls, and a mean-normalised crop that includes walls has a shifted mean. Neither effect is tested in any paper found (see Gaps).

### Gaps
- **No walled-bin evaluation was found.** No peer-reviewed evaluation of GG-CNN or GR-ConvNet in a walled bin was found in this round; MVGrasp's "packed" and "pile" scenes are on a table. The project's own `lit_table.md` records Töper et al. (IROS 2026) for Contact-GraspNet in bins; it was not re-opened here.
- **Simulator camera settings in the papers are unknown.** The simulator camera height and field of view behind GR-ConvNet v2's Table 7 are not stated in the part of the text read. It was not verified that those experiments used the third-party repo's camera settings.
- **No published depth-noise study for these networks was found.** No published study was found that adds structured depth noise or dropout to GG-CNN or GR-ConvNet inputs and measures sim-to-real effects. Search S11 returned AnyGrasp (arXiv:2212.08333) and GP-net (Maynooth repository) snippets about Gaussian and structured noise, but they were not opened and are not cited.

## Q4. Benchmark comparisons with other networks under controlled camera changes

### Takeaway
No benchmark was found that holds the scene fixed and varies camera height or field of view while comparing GG-CNN or GR-ConvNet with Contact-GraspNet, GraspNet-1Billion baselines or Dex-Net. The controlled comparisons that exist vary something else:
- the training dataset (Jacquard against Cornell)
- the viewpoint strategy (MVGrasp; Multi-View Picking)
- the camera pose for grasp-quality networks (VGQ-CNN against GQ-CNN)
- the grasp scale (scale-balanced GraspNet-1Billion)

### Cited Findings
- **Same tables, different networks (MVGrasp).** Simulated isolated-object success: GG-CNN 72.6%, GR-ConvNet 81.4%, DexNet 79.4%, GPD 78.7%, MVGrasp 92.6%. MVGrasp's gain comes from rendering object-centred virtual views, while the baselines get one global top-down view — [Kasaei & Kasaei, MVGrasp](https://ar5iv.labs.arxiv.org/html/2103.10997) [full text read, arXiv version]
- **Camera pose for GQ-CNN-style networks.** VGQ-CNN reaches 82.1% balanced accuracy across camera poses, and 74.2% against 76.6% for GQ-CNN with overhead cameras and top grasps — [Konrad et al., IJCNN 2022](https://arxiv.org/abs/2203.04874) [abstract only]
- **Grasp scale on GraspNet-1Billion (RealSense).** Small-scale AP is well below large-scale AP for the baseline: 9.44 against 54.13 on seen objects — [Ma & Huang, CoRL 2022](https://proceedings.mlr.press/v205/ma23a/ma23a.pdf) [full text read]
- **Training data, same camera (Jacquard paper).** The same network (AlexNet) trained on Cornell or on Jacquard was compared on both datasets and on simulated and real grasps (numbers in Q3) — [Depierre et al. 2018](https://arxiv.org/abs/1803.11469) [full text read; foundational]

### Inferences
- **These benchmarks do not separate crop and scale effects.** Comparisons between GG-CNN or GR-ConvNet and 6-DoF point-cloud methods confound crop and scale with representation: point-cloud methods take metric 3D input and have no pixel scale. The published benchmarks therefore cannot say how much of the planar networks' deficit is crop or scale.

### Gaps
- **GraspNet-1Billion per-camera table not read.** The GraspNet-1Billion CVPR 2020 paper has separate RealSense and Kinect splits, which are a natural cross-camera comparison. The CVF PDF and HTML both returned HTTP 403, so no per-camera numbers for its rectangle-based baselines are reported here.
- **No other controlled camera comparisons were found.** No 2021–2026 peer-reviewed benchmark was found that compares Contact-GraspNet, Dex-Net and GR-ConvNet or GG-CNN under a controlled change of camera height, field of view or resolution (searches S5, S6, S8, S17; pre-2015 searches S16 and S18 found nothing older).

## Search log

All searches 2026-12-24. Tool **WebSearch** (mode in brackets); "useful" means results opened and used, or used to confirm a venue.

| # | Exact query | Tool (mode) | Useful hits |
|---|---|---|---|
| S1 | `Morrison Corke Leitner "Learning robust, real-time, reactive robotic grasping" IJRR GG-CNN2 Jacquard` | WebSearch (standard) | 2 (IJRR record, RSS arXiv) |
| S2 | `GR-ConvNet GG-CNN simulation PyBullet camera height grasp success evaluation` | WebSearch (standard) | 4 (GR-ConvNet v2, MVGrasp, cognitive_robotics_manipulation repo, Durham repository entry) |
| S3 | `EGAD evolved grasping dataset GG-CNN grasp success complexity difficulty results` | WebSearch (standard) | 2 (EGAD, Prew et al.) |
| S4 | `grasp detection cross-dataset generalization Cornell Jacquard GR-ConvNet trained tested different dataset accuracy drop` | WebSearch (standard) | 2 (Jacquard, GR-ConvNet v2) |
| S5 | `generative grasping CNN sensitivity object scale camera distance pixel size depth image grasp detection robustness` | WebSearch (extended) | 2 (VGQ-CNN; Kim et al. *Robotics* 2023) |
| S6 | `"camera height" grasp detection GG-CNN OR GR-ConvNet accuracy distance to object experiment` | WebSearch (standard) | 0 new |
| S7 | `scale-balanced grasp detection small objects GraspNet-1Billion object scale` | WebSearch (standard) | 1 (Ma & Huang, CoRL 2022) |
| S8 | `gqcnn pre-trained model camera height intrinsics sensitivity documentation Dex-Net` | WebSearch (standard) | 1 (VGQ-CNN); FogROS snippet not opened |
| S9 | `"Learning robust, real-time, reactive robotic grasping" pdf eprints GG-CNN2 dilated` | WebSearch (standard) | 0 new (no open full text found) |
| S10 | `Cornell grasping dataset Kinect camera distance above table image capture setup pixels` | WebSearch (standard) | 1 (Lenz et al. IJRR 2015) |
| S11 | `depth noise simulation-to-real generative grasp network GG-CNN noise augmentation robustness evaluation` | WebSearch (standard) | 0 opened (AnyGrasp and GP-net leads only) |
| S12 | `target object crop segmentation then GR-ConvNet OR GG-CNN grasp cluttered bin object-centric input` | WebSearch (standard) | 0 peer-reviewed (one master's thesis, not used) |
| S13 | `grasp detection input resolution ablation 224 300 448 Cornell Jacquard generative network effect of image size` | WebSearch (standard) | 0 opened (preprint leads only) |
| S14 | `Kasaei MVGrasp "Robotics and Autonomous Systems" multi-view 3D object grasping highly cluttered` | WebSearch (standard) | 1 (venue and DOI, snippet) |
| S15 | `"Evaluating Gaussian Grasp Maps for Generative Grasping Models" Prew Breckon conference 2022` | WebSearch (standard) | 1 (venue IJCNN 2022, snippet) |
| S16 (pre-2015 check) | `learning grasp detection image patch scale camera distance invariance Saxena 2008 novel objects vision` | WebSearch (standard) | 1 (Saxena et al. NIPS 2006; no camera-distance study) |
| S17 | `GR-ConvNet bin picking evaluation cluttered bin success rate comparison Contact-GraspNet simulation 2023 2024` | WebSearch (standard) | 0 new |
| S18 (pre-2015 check) | `Jiang Moseson Saxena 2011 rectangle representation RGBD grasping Kinect distance scale of rectangles` | WebSearch (standard) | 0 on scale (ICRA 2011 paper located, not opened) |

**Pages opened** (tool **WebFetch**; PDFs converted locally with pdftotext and read):
- **Full text.**
  - GR-ConvNet: arXiv:1909.04810 abstract page and v4 PDF
  - GG-CNN: arXiv:1804.05172 PDF
  - Jacquard: arXiv:1803.11469 PDF
  - EGAD: arXiv:2003.01314v3 abstract page and PDF
  - Prew et al.: arXiv:2206.00432 PDF
  - Lenz et al. 2015: author PDF
  - Ma & Huang: PMLR 205 PDF
  - GR-ConvNet v2: PMC9415764
  - MVGrasp: ar5iv HTML, plus the arXiv abstract page
  - Kim et al.: MDPI *Robotics* 12(2):41
- **Abstract pages only.**
  - VGQ-CNN, arXiv:2203.04874
  - Multi-View Picking, arXiv:1809.08564
  - Saxena et al., NIPS 2006
- **Failed.**
  - HTTP 403: SAGE (IJRR GG-CNN), CVF GraspNet-1Billion PDF and HTML, the Durham repository file
  - The dro.dur.ac.uk page redirected and was not followed
  - The arXiv:2103.10997 PDF exceeded the size limit
  - The cognitive_robotics_manipulation `main` branch file returned HTTP 404; the `master` branch worked
- **Code (read-only browsing).**
  - skumra/robotic-grasping: README, `camera_data.py`, `cornell_data.py`, `jacquard_data.py`, `image.py`, `grasp_data.py`, `train_network.py`, `grasp_generator.py`
  - dougsm/ggcnn: README, `grasp_data.py`, `train_ggcnn.py`, `cornell_data.py`, `jacquard_data.py`
  - dougsm/ggcnn_kinova_grasping: README, `run_ggcnn.py`
  - SeyedHamidreza/cognitive_robotics_manipulation: README, `environment/env.py`, `simulation.py`

**Not searched:** IEEE Xplore and Google Scholar directly; no database APIs (OpenAlex, arXiv API) in this round. The project's `docs/phase2/lit_table.md` and `search_log.md` were read first; none of their entries cover grasp-network preprocessing.

## Future work ideas
- Measure GR-ConvNet and GG-CNN2 success against the object's mm/px, by scaling the input image rather than moving the camera. This would separate scale from viewpoint, which no paper found has done.
- Report the thesis rig's mm/px next to an estimate of Cornell's or Jacquard's, so the direction of the scale shift relative to training is explicit.
