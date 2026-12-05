using System;
using System.Collections.Generic;
using Antmicro.Renode.Peripherals;
using Antmicro.Renode.Peripherals.Bus;
using Antmicro.Renode.Peripherals.CPU;
namespace Antmicro.Renode.Peripherals.Miscellaneous
{
    // Diagnostic descriptor word storage only. No list launch, bus fetch or IRQ.
    public sealed class G2GpuDescriptor : IDoubleWordPeripheral, IKnownSize
    {
        public long Size => 0x10000;
        private readonly Dictionary<long,uint> values = new Dictionary<long,uint>();
        private void Reject(long offset)
        {
            Console.WriteLine("G2_GPU_REJECT offset={0:X}",offset);
            throw new CpuAbortException("unqualified GPU command access");
        }
        public uint ReadDoubleWord(long offset)
        {
            uint v;
            if(values.TryGetValue(offset,out v)) return v;
            Reject(offset);return 0;
        }
        public void WriteDoubleWord(long offset,uint value)
        {
            if(offset==0xF0 && value%4==0 || offset==0xF4 && value!=0)
                {values[offset]=value;return;}
            Reject(offset);
        }
        public void Reset() {values.Clear();}
    }
}
