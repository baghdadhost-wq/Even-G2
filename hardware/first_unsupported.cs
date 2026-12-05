using System;
using Antmicro.Renode.Core;
using Antmicro.Renode.Peripherals;
using Antmicro.Renode.Peripherals.Bus;
using Antmicro.Renode.Peripherals.CPU;

namespace Antmicro.Renode.Peripherals.Miscellaneous
{
    // Strict default trap; opt-in source-backed register storage diagnostics only.
    public sealed class G2FirstUnsupported : IBytePeripheral, IWordPeripheral, IDoubleWordPeripheral, IKnownSize
    {
        public G2FirstUnsupported(IMachine machine) { this.machine = machine; }
        private readonly IMachine machine;
        public long Size => 0x10000000;
        // Explicit one-read diagnostic only. Never auto-ack or simulate a transition.
        private bool resetSnapshotAvailable;
        private bool padKeyEnabled;
        private uint padKey;
        private bool pinConfigEnabled;
        private bool outputEnabled;
        private readonly uint[] wt = new uint[7], en = new uint[7];
        public void EnableOutputReference()
        {
            if(!pinConfigEnabled) throw new InvalidOperationException("PINCFG required");
            Array.Clear(wt,0,wt.Length); Array.Clear(en,0,en.Length);
            outputEnabled=true;
        }
        private int OutputReg(long offset, out int bank)
        {
            bank=-1;
            if(!outputEnabled || offset<0x10420 || offset>=0x104c8 || (offset&3)!=0) return -1;
            var index=(int)((offset-0x10420)/4);
            bank=index%7; return index/7;
        }
        private bool TryOutputWrite(long offset,uint value)
        {
            int bank; var reg=OutputReg(offset,out bank);
            if(reg<=0) return false;
            if(reg==3) en[bank]=value;
            else if(reg==4) en[bank]|=value;
            else if(reg==5) en[bank]&=~value;
            else
            {
                uint enabled=0;
                for(int bit=0;bit<32;bit++)
                {
                    uint mask=1u<<bit;
                    if((value&mask)==0) continue;
                    uint cfg=pinConfig[bank*32+bit];
                    if((cfg&0x08000000)!=0 || (cfg&15)!=3) return false;
                    uint mode=(cfg>>8)&3;
                    if(mode==2) return false;
                    if(mode==1 || (mode==3 && (en[bank]&mask)!=0)) enabled|=mask;
                }
                if(reg==1) wt[bank]|=enabled;
                else if(reg==2) wt[bank]&=~enabled;
                else return false;
            }
            Console.WriteLine("G2_OUTPUT_WRITE reg={0} bank={1}",reg,bank);
            return true;
        }
        private readonly uint[] pinConfig = new uint[224];
        private void ResetPinConfig()
        {
            for(int i=0;i<pinConfig.Length;i++) pinConfig[i]=(i==20 || i==21) ? 0u : 3u;
        }
        public void EnablePinConfigReference()
        {
            if(!padKeyEnabled) throw new InvalidOperationException("PADKEY required");
            ResetPinConfig();
            pinConfigEnabled=true;
        }
        private bool IsPinConfig(long offset) => offset >= 0x10000 && offset < 0x10380 && (offset & 3)==0;
        public void EnablePadKeyReference() { padKeyEnabled = true; padKey = 0; }
        private const uint McuPerfResetSnapshot = 0x20000009;
        public void EnableReferenceResetSnapshot() { resetSnapshotAvailable = true; }
        private void Reject(long offset, string operation, int width)
        {
            ICPU cpu;
            var pc = "unknown";
            if(machine.SystemBus.TryGetCurrentCPU(out cpu) && cpu is IControllableCPU)
                pc = ((IControllableCPU)cpu).PC.RawValue.ToString("X");
            Console.WriteLine("G2_FIRST_UNSUPPORTED pc={0} address={1:X} operation={2} width={3}", pc, 0x40000000L+offset, operation, width);
            throw new CpuAbortException("G2 diagnostic unsupported MMIO");
        }
        public byte ReadByte(long offset) { Reject(offset,"read",1); throw new InvalidOperationException(); }
        public ushort ReadWord(long offset) { Reject(offset,"read",2); throw new InvalidOperationException(); }
        public uint ReadDoubleWord(long offset)
        {
            int bank; var reg=OutputReg(offset,out bank);
            if(reg==0) return wt[bank];
            if(reg==3) return en[bank];
            if(pinConfigEnabled && IsPinConfig(offset)) return pinConfig[(int)((offset-0x10000)/4)];
            if(offset == 0x10400 && padKeyEnabled) return padKey;
            if(offset == 0x21000 && resetSnapshotAvailable)
            {
                resetSnapshotAvailable = false;
                Console.WriteLine("G2_REFERENCE_RESET_READ address=40021000 value={0:X8}", McuPerfResetSnapshot);
                return McuPerfResetSnapshot;
            }
            Reject(offset,"read",4); throw new InvalidOperationException();
        }
        public void WriteByte(long offset, byte value) { Reject(offset,"write",1); }
        public void WriteWord(long offset, ushort value) { Reject(offset,"write",2); }
        public void WriteDoubleWord(long offset, uint value)
        {
            if(TryOutputWrite(offset,value)) return;
            if(pinConfigEnabled && IsPinConfig(offset) && padKey==0x73 && (value & ~0x0c7fffffu)==0)
            {
                var index=(int)((offset-0x10000)/4);
                pinConfig[index]=value;
                Console.WriteLine("G2_PINCFG_WRITE pin={0}",index);
                return;
            }
            if(offset == 0x10400 && padKeyEnabled && (value == 0 || value == 0x73))
            {
                padKey = value;
                Console.WriteLine("G2_PADKEY_WRITE value={0:X8}", value);
                return;
            }
            Reject(offset,"write",4);
        }
        public void Reset() { resetSnapshotAvailable = false; padKeyEnabled = false; padKey = 0; pinConfigEnabled=false; outputEnabled=false; Array.Clear(wt,0,wt.Length); Array.Clear(en,0,en.Length); ResetPinConfig(); }
    }
}
