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
        public void Reset() { resetSnapshotAvailable = false; padKeyEnabled = false; padKey = 0; pinConfigEnabled=false; ResetPinConfig(); }
    }
}
