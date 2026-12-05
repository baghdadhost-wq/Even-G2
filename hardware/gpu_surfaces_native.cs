using System;
using System.Collections.Generic;
using Antmicro.Renode.Peripherals;
using Antmicro.Renode.Peripherals.Bus;
using Antmicro.Renode.Peripherals.CPU;
namespace Antmicro.Renode.Peripherals.Miscellaneous
{
    // Explicitly written surface registers only. No command completion, DMA or GPU reset parity.
    public sealed class G2GpuSurfaces : IDoubleWordPeripheral, IKnownSize
    {
        public long Size => 0x10000;
        private readonly Dictionary<long,uint> values = new Dictionary<long,uint>();
        private bool Qualified(long offset)
        {
            return offset>=0 && offset<=0x38 && (offset%16==0 || offset%16==4 || offset%16==8);
        }
        private void Reject(long offset)
        {
            Console.WriteLine("G2_GPU_REJECT offset={0:X}",offset);
            throw new CpuAbortException("unqualified GPU access");
        }
        public uint ReadDoubleWord(long offset)
        {
            uint result;
            if(Qualified(offset) && values.TryGetValue(offset,out result)) return result;
            Reject(offset);return 0;
        }
        public void WriteDoubleWord(long offset,uint value)
        {
            if(!Qualified(offset) || (offset%16==0 && value%4!=0)) {Reject(offset);return;}
            values[offset]=value;
        }
        public void Reset() { values.Clear(); }
    }
}
