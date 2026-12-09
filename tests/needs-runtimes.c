/* Test program for winsys-detect: links against D3DX9 and the Visual C++ 2013
 * runtime, so TiteOS should offer "d3dx9" and "vcrun2013". */
#include <windows.h>
#include <d3dx9.h>
int main(void) { D3DXMATRIX a, b, c; D3DXMatrixMultiply(&c, &a, &b); return 0; }
