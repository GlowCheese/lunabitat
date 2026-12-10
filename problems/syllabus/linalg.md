# Linear algebra (`linalg`)

DRAFT for the owner's review (v3 phase 1, D-019); nothing reads this file yet.

The foundation CV leans on most (D-016). Each `##` heading is a block (F-010): a few skills that are learnt together, with a goal, reading, and a gate problem once it is written. A skill lists the skills to learn first after `· after:`, possibly from other subjects. The blocks are in learning order. Skills marked *moved* are existing CV skills whose id stays the same, so the problems that already train them count here.

Reading for the whole subject: 3Blue1Brown, *Essence of linear algebra* (https://www.3blue1brown.com/topics/linear-algebra); Boyd and Vandenberghe, *Introduction to Applied Linear Algebra* (VMLS, free, https://web.stanford.edu/~boyd/vmls/); Strang, MIT 18.06 (https://ocw.mit.edu/courses/18-06-linear-algebra-spring-2010/) and 18.065 (https://ocw.mit.edu/courses/18-065-matrix-methods-in-data-analysis-signal-processing-and-machine-learning-spring-2018/).

## vectors — Vectors, dot products and projections

goal: compute and picture linear combinations, lengths, angles and projections, and use the cross product for normals, areas and orientation.
read: 3Blue1Brown "Vectors", "Linear combinations, span, and basis vectors", "Dot products and duality", "Cross products"; VMLS "Vectors", "Norm and distance".

- linear-combination: vectors as arrows and as arrays; linear combinations and their span in 2D and 3D
- dot-product: dot product, norm, distance, angle and cosine similarity · after: linear-combination
- vector-projection: projecting onto a direction; splitting a vector into parallel and orthogonal parts · after: dot-product
- cross-product: the 3D cross product for normals, areas and left/right orientation tests · after: dot-product

Builds into CV: homogeneous-coordinates (the line through two points is a cross product).

## linear-maps — Matrices as linear maps

goal: read a matrix as the map it performs, build 2D transforms from where they send the basis, and compose them in the right order.
read: 3Blue1Brown "Linear transformations and matrices", "Matrix multiplication as composition", "Three-dimensional linear transformations", "Nonsquare matrices"; VMLS "Matrices", "Matrix multiplication".

- matrix-vector: a matrix times a vector, as a combination of columns and as dot products with rows · after: linear-combination, dot-product
- matrix-product: a product as a composed map: order, associativity, block products · after: matrix-vector
- transforms-2d: rotation, scaling, shear and reflection matrices; reading a map off the images of the basis · after: matrix-vector
- transpose: transpose and symmetric matrices, (AB)ᵀ = BᵀAᵀ, xᵀAy as a dot product · after: matrix-product

Builds into CV: affine-transform.

## linear-systems — Linear systems, inverses and determinants

goal: decide whether Ax = b has no, one or infinitely many solutions, solve it by elimination, and know when a matrix is invertible and what its determinant measures.
read: 3Blue1Brown "The determinant", "Inverse matrices, column space and null space"; VMLS "Linear equations", "Matrix inverses"; 18.06 lectures 2–10.

- elimination: Gaussian elimination, pivots, row echelon form and the LU factorisation · after: matrix-vector
- rank-nullspace: rank, column space and null space; the whole solution set of Ax = b · after: elimination
- matrix-inverse: the inverse and when it exists; solving a system instead of forming the inverse · after: elimination, matrix-product
- determinant: the determinant as signed area or volume scale; det(AB) and singularity · after: transforms-2d

Builds into CV: inverse-mapping (an inverse warp is the inverse map).

## orthogonality — Bases, change of basis and orthogonality

goal: express vectors and maps in another basis, recognise orthogonal matrices, and orthogonalise a set of vectors.
read: 3Blue1Brown "Change of basis"; VMLS "Linear independence"; 18.06 lectures 9, 14, 17.

- basis: linear independence, basis, dimension and coordinates in a basis · after: rank-nullspace
- change-of-basis: changing coordinates; similar matrices P⁻¹AP as one map seen in two bases · after: basis, matrix-inverse
- orthogonal-matrix: orthonormal bases and QᵀQ = I; rotations and reflections keep lengths and angles · after: basis, transpose
- gram-schmidt: Gram–Schmidt orthogonalisation and the QR factorisation · after: vector-projection, orthogonal-matrix

Builds into CV: pinhole-camera (world to camera coordinates, the rotation in [R | t]).

## least-squares — Least squares

goal: fit an overdetermined system in the least-squares sense, see the answer as a projection, and solve it stably.
read: VMLS "Least squares", "Least squares data fitting", "Multi-objective least squares"; 18.06 lectures 15–16.

- least-squares: ordinary least squares and the normal equations · after: rank-nullspace, transpose (*moved* from CV `fitting`)
- projection-matrix: projection onto a column space; the residual is orthogonal to the columns · after: least-squares, vector-projection
- qr-least-squares: least squares through QR, and why forming AᵀA loses precision · after: least-squares, gram-schmidt
- regularized-least-squares: ridge (Tikhonov) and weighted least squares · after: least-squares

Builds into CV: total-least-squares, camera-calibration; lucas-kanade already trains least-squares.

## eigen — Eigenvalues and eigenvectors

goal: find and interpret eigenvalues and eigenvectors, diagonalise to take powers, and read a symmetric matrix as an ellipse.
read: 3Blue1Brown "Eigenvectors and eigenvalues", "A quick trick for computing eigenvalues"; 18.06 lectures 21–22, 25–27.

- eigenpairs: eigenvalues and eigenvectors; the characteristic polynomial of small matrices · after: determinant, rank-nullspace
- diagonalization: A = VΛV⁻¹, matrix powers, linear recurrences and Markov chains · after: eigenpairs, change-of-basis
- symmetric-eigen: the spectral theorem: real eigenvalues and orthogonal eigenvectors · after: eigenpairs, orthogonal-matrix
- quadratic-forms: quadratic forms, positive definiteness, and the ellipse xᵀAx = 1 · after: symmetric-eigen
- power-iteration: power iteration and the Rayleigh quotient · after: eigenpairs

Builds into CV: structure-tensor and harris-corners (the eigenvalues of the structure tensor), total-least-squares.

## svd — Singular value decomposition

goal: decompose any matrix as rotate, scale, rotate, approximate it with low rank, and solve homogeneous and ill-conditioned problems with it.
read: 18.06 lecture 29; 18.065 lectures 6–9.

- svd: A = UΣVᵀ as rotate, scale, rotate; singular values from AᵀA · after: symmetric-eigen
- low-rank-approximation: the truncated SVD as the best rank-k approximation (Eckart–Young) · after: svd
- pseudo-inverse: the Moore–Penrose pseudo-inverse and minimum-norm solutions · after: svd, least-squares
- svd-least-squares: homogeneous least squares (min ‖Ax‖ with ‖x‖ = 1) as the smallest singular vector · after: svd (*moved* from CV `camera`)
- condition-number: the condition number from singular values, and why normalising the data helps · after: svd

Builds into CV: homography, epipolar-geometry (through svd-least-squares), point-normalization (through condition-number).

## pca — Covariance and principal components

goal: summarise a point cloud by its covariance, find its principal directions, and whiten it.
read: Shlens, *A tutorial on principal component analysis* (https://arxiv.org/abs/1404.1100).

- covariance-matrix: centring data, and the covariance matrix as an ellipse · after: quadratic-forms, transpose
- pca: principal components by eigendecomposition or SVD; explained variance · after: covariance-matrix, svd (*moved* from `learning`; eigenfaces stays an application)
- whitening: whitening and the Mahalanobis distance · after: pca
