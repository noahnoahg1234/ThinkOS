/* Test program: creates a Direct3D 11 device and prints which adapter and
 * which d3d11.dll it got, to check that DXVK is in use. */
#define COBJMACROS
#include <windows.h>
#include <stdio.h>
#include <d3d11.h>
#include <dxgi.h>
int main(void) {
    ID3D11Device *dev = NULL; D3D_FEATURE_LEVEL fl = 0;
    HRESULT hr = D3D11CreateDevice(NULL, D3D_DRIVER_TYPE_HARDWARE, NULL, 0, NULL, 0,
                                   D3D11_SDK_VERSION, &dev, &fl, NULL);
    printf("D3D11CreateDevice hr=0x%08lx feature_level=0x%x\n", (unsigned long)hr, fl);
    if (FAILED(hr)) return 1;
    IDXGIDevice *xdev; IDXGIAdapter *ad; DXGI_ADAPTER_DESC d;
    ID3D11Device_QueryInterface(dev, &IID_IDXGIDevice, (void **)&xdev);
    IDXGIDevice_GetAdapter(xdev, &ad);
    IDXGIAdapter_GetDesc(ad, &d);
    wprintf(L"adapter: %ls\n", d.Description);
    HMODULE m = GetModuleHandleA("d3d11.dll"); char path[MAX_PATH];
    GetModuleFileNameA(m, path, sizeof path);
    printf("d3d11 loaded from: %s\n", path);
    return 0;
}
